"""Build and render a Blender scene from a Claude-authored JSON scene plan.

Run:
  blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json
The JSON uses LOCAL paths for HDRI and texture maps. The script never downloads assets.
"""
import bpy, json, math, os, sys
from mathutils import Vector

def args_after_separator():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    spec=None
    for i,arg in enumerate(args):
        if arg=="--spec" and i+1<len(args): spec=args[i+1]
    if not spec: raise SystemExit("Missing --spec scene.json")
    return os.path.abspath(spec)

def image_node(nodes, links, path, socket, colorspace="Non-Color"):
    if not path or not os.path.isfile(path): return None
    image=bpy.data.images.load(path, check_existing=True)
    try: image.colorspace_settings.name=colorspace
    except Exception: pass
    node=nodes.new("ShaderNodeTexImage"); node.image=image; node.label=os.path.basename(path)
    if socket=="Normal":
        normal=nodes.new("ShaderNodeNormalMap"); links.new(node.outputs["Color"],normal.inputs["Color"]); return normal.outputs["Normal"]
    if socket=="Displacement":
        disp=nodes.new("ShaderNodeDisplacement"); links.new(node.outputs["Color"],disp.inputs["Height"]); return disp.outputs["Displacement"]
    return node.outputs["Color"]

def make_material(name, data):
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    nodes=mat.node_tree.nodes; links=mat.node_tree.links; bsdf=nodes.get("Principled BSDF")
    if not bsdf: return mat
    bsdf.inputs["Base Color"].default_value=tuple(data.get("base_color",[0.8,0.8,0.8,1]))
    bsdf.inputs["Metallic"].default_value=float(data.get("metallic",0))
    bsdf.inputs["Roughness"].default_value=float(data.get("roughness",0.5))
    maps=data.get("textures",{})
    for key,socket,space in (("basecolor","Base Color","sRGB"),("roughness","Roughness","Non-Color"),("metallic","Metallic","Non-Color"),("normal","Normal","Non-Color")):
        output=image_node(nodes,links,maps.get(key),socket,space)
        if output:
            if key=="normal": links.new(output,bsdf.inputs["Normal"])
            else: links.new(output,bsdf.inputs[socket])
    return mat

def add_primitive(item):
    primitive=item.get("primitive","cube")
    ops={"cube":bpy.ops.mesh.primitive_cube_add,"sphere":bpy.ops.mesh.primitive_uv_sphere_add,
         "plane":bpy.ops.mesh.primitive_plane_add,"cylinder":bpy.ops.mesh.primitive_cylinder_add,
         "cone":bpy.ops.mesh.primitive_cone_add,"torus":bpy.ops.mesh.primitive_torus_add}
    ops[primitive](location=item.get("location",[0,0,0]))
    obj=bpy.context.object; obj.name=item.get("name",primitive.title())
    obj.rotation_euler=tuple(math.radians(v) for v in item.get("rotation", [0,0,0]))
    obj.scale=tuple(item.get("scale",[1,1,1]))
    if item.get("material"): obj.data.materials.append(make_material(item.get("name","Material"),item["material"]))
    for key in item.get("animation",[]):
        frame=int(key["frame"])
        if "location" in key: obj.location=key["location"]; obj.keyframe_insert(data_path="location",frame=frame)
        if "rotation" in key:
            obj.rotation_euler=[math.radians(v) for v in key["rotation"]]; obj.keyframe_insert(data_path="rotation_euler",frame=frame)
        if "scale" in key: obj.scale=key["scale"]; obj.keyframe_insert(data_path="scale",frame=frame)
    return obj

def build(spec):
    scene=bpy.context.scene; settings=spec.get("scene",{})
    scene.render.engine=settings.get("engine","BLENDER_EEVEE_NEXT")
    scene.render.fps=int(settings.get("fps",24)); scene.frame_start=1; scene.frame_end=int(settings.get("frames",120))
    width,height=settings.get("resolution",[1920,1080])
    scene.render.resolution_x=width; scene.render.resolution_y=height; scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="FFMPEG"; scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"
    scene.render.filepath=spec.get("render",{}).get("output","//renders/shot")
    scene.render.image_settings.color_mode="RGB"
    scene.render.film_transparent=False
    scene.render.resolution_percentage=int(spec.get("render",{}).get("resolution_percentage",100))
    scene.render.image_settings.color_depth="8"
    scene.view_settings.view_transform=spec.get("render",{}).get("view_transform","AgX")
    hdri=spec.get("hdri")
    if hdri:
        if not os.path.isfile(hdri): raise FileNotFoundError("HDRI not found: "+hdri)
        world=scene.world or bpy.data.worlds.new("Poly Haven Environment"); scene.world=world; world.use_nodes=True
        nodes=world.node_tree.nodes; links=world.node_tree.links
        env=nodes.new("ShaderNodeTexEnvironment"); env.image=bpy.data.images.load(hdri,check_existing=True)
        bg=nodes.get("Background"); output=nodes.get("World Output")
        links.new(env.outputs["Color"],bg.inputs["Color"]); bg.inputs["Strength"].default_value=float(spec.get("lighting",{}).get("hdri_strength",1.0))
    for item in spec.get("objects",[]): add_primitive(item)
    camdata=bpy.data.cameras.new("Production Camera"); camera=bpy.data.objects.new("Production Camera",camdata); scene.collection.objects.link(camera)
    camera.location=spec.get("camera",{}).get("location",[6,-8,5])
    target=Vector(spec.get("camera",{}).get("target",[0,0,0])); direction=target-Vector(camera.location)
    camera.rotation_euler=direction.to_track_quat("-Z","Y").to_euler()
    camera.data.lens=float(spec.get("camera",{}).get("lens",50)); scene.camera=camera
    if spec.get("lighting",{}).get("add_key_light",True):
        data=bpy.data.lights.new("Production Key","AREA"); light=bpy.data.objects.new("Production Key",data); scene.collection.objects.link(light)
        light.location=spec.get("lighting",{}).get("key_location",[4,-4,6]); data.energy=float(spec.get("lighting",{}).get("key_energy",900)); data.shape="DISK"; data.size=5
        light.rotation_euler=(Vector([0,0,0])-light.location).to_track_quat("-Z","Y").to_euler()
    scene.frame_set(1)
    os.makedirs(os.path.dirname(os.path.abspath(scene.render.filepath)) or ".",exist_ok=True)
    if spec.get("render",{}).get("save_blend",True):
        blend_path=spec.get("render",{}).get("blend_output","//production_scene.blend")
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(blend_path))
    bpy.ops.render.render(animation=True)

if __name__=="__main__":
    path=args_after_separator()
    with open(path,encoding="utf-8") as f: scene_spec=json.load(f)
    build(scene_spec)

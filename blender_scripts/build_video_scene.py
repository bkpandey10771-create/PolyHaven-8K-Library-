"""Build a Blender scene from a Claude-authored JSON plan and render H.264 video.

Run:
  blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json [--device CPU|GPU]
The HDRI, texture and model paths in the plan must exist on the render machine.
"""
import bpy, json, math, os, sys
from mathutils import Vector

def cli_args():
    args=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    def value(flag, default=None):
        try: return args[args.index(flag)+1]
        except (ValueError, IndexError): return default
    spec=value("--spec")
    if not spec: raise SystemExit("Missing --spec scene.json")
    device=(value("--device","CPU") or "CPU").upper()
    if device not in {"CPU","GPU"}: raise SystemExit("--device must be CPU or GPU")
    return os.path.abspath(spec),device

def image_node(nodes,links,path,socket,colorspace="Non-Color"):
    if not path: return None
    if not os.path.isfile(path): raise FileNotFoundError("Texture not found: "+path)
    image=bpy.data.images.load(path,check_existing=True)
    try: image.colorspace_settings.name=colorspace
    except Exception: pass
    node=nodes.new("ShaderNodeTexImage"); node.image=image; node.label=os.path.basename(path)
    if socket=="Normal":
        normal=nodes.new("ShaderNodeNormalMap"); links.new(node.outputs["Color"],normal.inputs["Color"]); return normal.outputs["Normal"]
    return node.outputs["Color"]

def make_material(name,data):
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    nodes=mat.node_tree.nodes; links=mat.node_tree.links; bsdf=nodes.get("Principled BSDF")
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

def import_model(path):
    if not os.path.isfile(path): raise FileNotFoundError("Model not found: "+path)
    ext=os.path.splitext(path)[1].lower()
    if ext in {".glb",".gltf"}: bpy.ops.import_scene.gltf(filepath=path)
    elif ext==".fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif ext==".obj":
        if hasattr(bpy.ops.wm,"obj_import"): bpy.ops.wm.obj_import(filepath=path)
        else: bpy.ops.import_scene.obj(filepath=path)
    elif ext==".stl":
        if hasattr(bpy.ops.wm,"stl_import"): bpy.ops.wm.stl_import(filepath=path)
        else: bpy.ops.import_mesh.stl(filepath=path)
    else: raise ValueError("Unsupported model format: "+ext)
    return list(bpy.context.selected_objects)

def animate(obj,keys):
    for key in keys:
        frame=int(key["frame"])
        for prop,path in (("location","location"),("rotation","rotation_euler"),("scale","scale")):
            if prop not in key: continue
            value=key[prop]
            if prop=="rotation": value=[math.radians(v) for v in value]
            setattr(obj,path,value); obj.keyframe_insert(data_path=path,frame=frame)

def apply_character_pipeline(imported_objects,item):
    """Animate an imported rig and facial shape keys; optionally generate a Rigify rig from a supplied metarig."""
    rig_cfg=item.get("rig",{})
    rig_obj=next((o for o in imported_objects if o.type=="ARMATURE"),None)
    if rig_cfg.get("generate_rigify"):
        try:
            bpy.ops.preferences.addon_enable(module="rigify")
        except Exception as exc:
            raise RuntimeError("Rigify is unavailable in this Blender installation; enable the bundled Rigify add-on.") from exc
        metarig_name=rig_cfg.get("metarig_object")
        metarig=bpy.data.objects.get(metarig_name) if metarig_name else rig_obj
        if not metarig or metarig.type!="ARMATURE":
            raise RuntimeError("Rigify requires rig.metarig_object naming an imported Rigify human metarig armature.")
        bpy.ops.object.select_all(action="DESELECT"); metarig.select_set(True); bpy.context.view_layer.objects.active=metarig
        bpy.ops.object.mode_set(mode="POSE")
        bpy.ops.pose.rigify_generate()
        bpy.ops.object.mode_set(mode="OBJECT")
        rig_obj=next((o for o in bpy.context.selected_objects if o.type=="ARMATURE" and o.name!=metarig.name),None)
        if not rig_obj:
            rig_obj=next((o for o in bpy.context.scene.objects if o.type=="ARMATURE" and o.name!=metarig.name),None)
        if not rig_obj: raise RuntimeError("Rigify generation did not produce a rig object.")
        if rig_cfg.get("bind_meshes",True):
            meshes=[o for o in imported_objects if o.type=="MESH"]
            bpy.ops.object.select_all(action="DESELECT")
            for mesh in meshes: mesh.select_set(True); mesh.parent=None
            rig_obj.select_set(True); bpy.context.view_layer.objects.active=rig_obj
            try: bpy.ops.object.parent_set(type="ARMATURE_AUTO")
            except Exception as exc: raise RuntimeError("Automatic skin weighting failed. Check mesh topology and metarig fit.") from exc
    if rig_cfg.get("action_name"):
        action=bpy.data.actions.get(rig_cfg["action_name"])
        if not action: raise RuntimeError("Animation action not found: "+rig_cfg["action_name"])
        if not rig_obj: raise RuntimeError("rig.action_name requested but imported model contains no armature.")
        rig_obj.animation_data_create(); rig_obj.animation_data.action=action
    if rig_cfg.get("pose_keys"):
        if not rig_obj: raise RuntimeError("rig.pose_keys requested but imported model contains no armature.")
        bpy.context.view_layer.objects.active=rig_obj
        for key in rig_cfg["pose_keys"]:
            frame=int(key["frame"])
            for bone_name,pose in key.get("bones",{}).items():
                bone=rig_obj.pose.bones.get(bone_name)
                if not bone: raise RuntimeError("Pose bone not found on rig: "+bone_name)
                bone.rotation_mode="XYZ"
                if "rotation" in pose:
                    bone.rotation_euler=[math.radians(v) for v in pose["rotation"]]
                    bone.keyframe_insert(data_path="rotation_euler",frame=frame)
                if "location" in pose:
                    bone.location=pose["location"]; bone.keyframe_insert(data_path="location",frame=frame)
                if "scale" in pose:
                    bone.scale=pose["scale"]; bone.keyframe_insert(data_path="scale",frame=frame)
    face_cfg=item.get("face",{})
    viseme_keys=list(face_cfg.get("visemes",[]))
    cue_file=face_cfg.get("rhubarb_json")
    if cue_file:
        if not os.path.isfile(cue_file): raise FileNotFoundError("Rhubarb lip-sync JSON not found: "+cue_file)
        with open(cue_file,encoding="utf-8") as handle: cues=json.load(handle).get("mouthCues",[])
        mapping=face_cfg.get("rhubarb_map",{"A":"viseme_A","B":"viseme_B","C":"viseme_C","D":"viseme_D","E":"viseme_E","F":"viseme_F","X":"viseme_rest"})
        fps=bpy.context.scene.render.fps; start=bpy.context.scene.frame_start
        for cue in cues:
            shape_name=mapping.get(cue.get("mouthShape"))
            if not shape_name: continue
            first=start+round(float(cue["start"])*fps); last=start+round(float(cue["end"])*fps)
            weights={name:0.0 for name in mapping.values()}
            weights[shape_name]=1.0
            viseme_keys.append({"frame":first,"weights":weights})
            viseme_keys.append({"frame":last,"weights":{name:0.0 for name in mapping.values()}})
    for key in viseme_keys:
        frame=int(key["frame"])
        for mesh in (o for o in imported_objects if o.type=="MESH" and o.data.shape_keys):
            blocks=mesh.data.shape_keys.key_blocks
            for name,value in key.get("weights",{}).items():
                shape=blocks.get(name)
                if not shape: raise RuntimeError("Facial shape key not found: "+name)
                shape.value=float(value); shape.keyframe_insert(data_path="value",frame=frame)
    return rig_obj

def smooth_animation_curves():
    for action in bpy.data.actions:
        for curve in getattr(action,"fcurves",[]):
            for point in curve.keyframe_points:
                point.interpolation="BEZIER"
                point.handle_left_type="AUTO_CLAMPED"; point.handle_right_type="AUTO_CLAMPED"

def add_object(item):
    if item.get("model_path"):
        objects=import_model(item["model_path"])
        if not objects: raise RuntimeError("Model import produced no objects: "+item["model_path"])
        character_rig=apply_character_pipeline(objects,item)
        root=bpy.data.objects.new(item.get("name","Imported Asset")+" Root",None)
        bpy.context.scene.collection.objects.link(root)
        for child in objects:
            if character_rig and child.type=="MESH" and child.parent==character_rig:
                continue
            child.parent=root
        if character_rig and character_rig not in objects:
            character_rig.parent=root
        obj=root
    else:
        primitive=item.get("primitive","cube")
        ops={"cube":bpy.ops.mesh.primitive_cube_add,"sphere":bpy.ops.mesh.primitive_uv_sphere_add,
             "plane":bpy.ops.mesh.primitive_plane_add,"cylinder":bpy.ops.mesh.primitive_cylinder_add,
             "cone":bpy.ops.mesh.primitive_cone_add,"torus":bpy.ops.mesh.primitive_torus_add}
        if primitive not in ops: raise ValueError("Unsupported primitive: "+primitive)
        ops[primitive](location=item.get("location",[0,0,0]))
        obj=bpy.context.object
        if item.get("material"): obj.data.materials.append(make_material(item.get("name","Material"),item["material"]))
    obj.name=item.get("name",obj.name)
    obj.location=item.get("location",[0,0,0])
    obj.rotation_euler=[math.radians(v) for v in item.get("rotation",[0,0,0])]
    obj.scale=item.get("scale",[1,1,1])
    animate(obj,item.get("animation",[]))
    return obj

def set_cycles_device(device):
    scene=bpy.context.scene
    if scene.render.engine!="CYCLES": return
    scene.cycles.device=device
    if device=="GPU":
        prefs=bpy.context.preferences.addons.get("cycles")
        if not prefs: raise RuntimeError("Cycles preferences unavailable; cannot enable GPU.")
        gpu=[]
        devices=[]
        selected_backend=None
        for backend in ("OPTIX","CUDA","HIP","ONEAPI","METAL"):
            try:
                prefs.preferences.compute_device_type=backend
                prefs.preferences.get_devices()
                devices=list(prefs.preferences.devices)
                gpu=[d for d in devices if d.type!="CPU"]
                if gpu:
                    selected_backend=backend
                    break
            except Exception:
                continue
        print("Cycles compute backend:",selected_backend or "none")

        if not gpu: raise RuntimeError("No supported Cycles GPU device detected. Retry with --device CPU.")
        for d in devices: d.use=(d.type!="CPU")
        print("Cycles GPU devices:",", ".join(d.name for d in gpu if d.use))

def build(spec,device):
    scene=bpy.context.scene; settings=spec.get("scene",{}); render=spec.get("render",{})
    requested=settings.get("engine","BLENDER_EEVEE_NEXT")
    engines={x.identifier for x in scene.render.bl_rna.properties["engine"].enum_items}
    if requested not in engines and requested=="BLENDER_EEVEE_NEXT" and "BLENDER_EEVEE" in engines:
        requested="BLENDER_EEVEE"
        print("Blender compatibility: using legacy Eevee engine.")
    if requested not in engines: raise RuntimeError("Render engine unavailable in this Blender build: "+requested)
    scene.render.engine=requested
    scene.render.fps=int(settings.get("fps",24)); scene.frame_start=int(settings.get("frame_start",1)); scene.frame_end=int(settings.get("frames",120))
    width,height=settings.get("resolution",[1920,1080])
    scene.render.resolution_x=width; scene.render.resolution_y=height
    scene.render.resolution_percentage=int(render.get("resolution_percentage",100))
    # Blender 5.0 gates output formats by media_type; set VIDEO before FFMPEG.
    if hasattr(scene.render.image_settings,"media_type"):
        scene.render.image_settings.media_type="VIDEO"
    scene.render.image_settings.file_format="FFMPEG"
    scene.render.ffmpeg.format="MPEG4"; scene.render.ffmpeg.codec="H264"
    scene.render.ffmpeg.constant_rate_factor=render.get("quality","HIGH")
    scene.render.ffmpeg.ffmpeg_preset=render.get("ffmpeg_preset","GOOD")
    scene.render.image_settings.color_mode="RGB"; scene.render.film_transparent=False
    scene.view_settings.view_transform=render.get("view_transform","AgX")
    if requested=="CYCLES":
        scene.cycles.samples=int(render.get("samples",64))
        scene.cycles.use_denoising=bool(render.get("denoise",True))
    set_cycles_device(device)
    hdri=spec.get("hdri")
    if hdri:
        if not os.path.isfile(hdri): raise FileNotFoundError("HDRI not found: "+hdri)
        world=scene.world or bpy.data.worlds.new("Poly Haven Environment"); scene.world=world; world.use_nodes=True
        nodes=world.node_tree.nodes; links=world.node_tree.links
        env=nodes.new("ShaderNodeTexEnvironment"); env.image=bpy.data.images.load(hdri,check_existing=True)
        links.new(env.outputs["Color"],nodes.get("Background").inputs["Color"])
        nodes.get("Background").inputs["Strength"].default_value=float(spec.get("lighting",{}).get("hdri_strength",1))
    for item in spec.get("objects",[]): add_object(item)
    camera_data=bpy.data.cameras.new("Production Camera")
    camera=bpy.data.objects.new("Production Camera",camera_data); scene.collection.objects.link(camera)
    cam=spec.get("camera",{}); camera.location=cam.get("location",[6,-8,5])
    target=Vector(cam.get("target",[0,0,0])); camera.rotation_euler=(target-Vector(camera.location)).to_track_quat("-Z","Y").to_euler()
    camera.data.lens=float(cam.get("lens",50)); scene.camera=camera
    for key in cam.get("animation",[]):
        frame=int(key["frame"])
        if "location" in key: camera.location=key["location"]; camera.keyframe_insert(data_path="location",frame=frame)
        if "target" in key:
            target=Vector(key["target"]); camera.rotation_euler=(target-Vector(camera.location)).to_track_quat("-Z","Y").to_euler()
            camera.keyframe_insert(data_path="rotation_euler",frame=frame)
    lighting=spec.get("lighting",{})
    if lighting.get("add_key_light",True):
        data=bpy.data.lights.new("Production Key","AREA"); light=bpy.data.objects.new("Production Key",data); scene.collection.objects.link(light)
        light.location=lighting.get("key_location",[4,-4,6]); data.energy=float(lighting.get("key_energy",900)); data.shape="DISK"; data.size=float(lighting.get("key_size",5))
        light.rotation_euler=(Vector([0,0,0])-light.location).to_track_quat("-Z","Y").to_euler()
    if cam.get("dof",{}).get("enabled"):
        camera.data.dof.use_dof=True
        focus=bpy.data.objects.get(cam["dof"].get("focus_object",""))
        if focus: camera.data.dof.focus_object=focus
        camera.data.dof.aperture_fstop=float(cam["dof"].get("fstop",2.8))
    if render.get("motion_blur",False) and hasattr(scene.render,"use_motion_blur"):
        scene.render.use_motion_blur=True
    smooth_animation_curves()
    scene.frame_set(scene.frame_start)
    output=render.get("output","//renders/final_video")
    output_path=os.path.abspath(output) if not output.startswith("//") else bpy.path.abspath(output)
    scene.render.filepath=output_path
    os.makedirs(os.path.dirname(output_path) or ".",exist_ok=True)
    if render.get("save_blend",True):
        blend=render.get("blend_output","//production_scene.blend")
        blend_path=os.path.abspath(blend) if not blend.startswith("//") else bpy.path.abspath(blend)
        os.makedirs(os.path.dirname(blend_path) or ".",exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print("RENDER_CONFIG",json.dumps({"engine":requested,"device":device,"fps":scene.render.fps,"frames":scene.frame_end-scene.frame_start+1,"resolution":[width,height],"output":output_path}))
    bpy.ops.render.render(animation=True)
    rendered_file=output_path if output_path.lower().endswith(".mp4") else output_path+".mp4"
    if not os.path.isfile(rendered_file): raise RuntimeError("Blender finished without creating the expected MP4: "+rendered_file)
    print("RENDER_COMPLETE",rendered_file,os.path.getsize(rendered_file))

if __name__=="__main__":
    path,device=cli_args()
    with open(path,encoding="utf-8") as f: scene_spec=json.load(f)
    build(scene_spec,device)

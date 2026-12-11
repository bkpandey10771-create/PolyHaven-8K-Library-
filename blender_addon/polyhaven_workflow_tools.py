"""Poly Haven Blender helpers: HDRI world, PBR material, and model import.
Install as a Blender add-on (Edit > Preferences > Add-ons > Install from Disk).
"""
bl_info = {"name":"Poly Haven Workflow Tools","author":"PolyHaven-8K-Library contributors",
           "version":(1,0,0),"blender":(3,6,0),"location":"View3D > Sidebar > Poly Haven",
           "description":"Set up local Poly Haven HDRIs, PBR textures and model files","category":"Material"}

import bpy, os
from bpy.props import StringProperty, BoolProperty
from bpy.types import Operator, Panel, PropertyGroup

def _images(folder):
    exts={".png",".jpg",".jpeg",".tif",".tiff",".exr",".hdr"}
    return [os.path.join(folder,f) for f in os.listdir(folder) if os.path.splitext(f)[1].lower() in exts]

class PH_Settings(PropertyGroup):
    hdri_path: StringProperty(name="HDRI", subtype="FILE_PATH")
    texture_folder: StringProperty(name="Texture Folder", subtype="DIR_PATH")
    model_path: StringProperty(name="Model File", subtype="FILE_PATH")
    use_cycles: BoolProperty(name="Use Cycles", default=False)

class PH_OT_hdri(Operator):
    bl_idname="polyhaven.set_hdri"; bl_label="Apply HDRI to World"
    def execute(self, context):
        path=bpy.path.abspath(context.scene.ph_settings.hdri_path)
        if not os.path.isfile(path): self.report({"ERROR"},"Choose a local .hdr or .exr file"); return {"CANCELLED"}
        world=context.scene.world or bpy.data.worlds.new("Poly Haven World"); context.scene.world=world
        world.use_nodes=True; nodes=world.node_tree.nodes; links=world.node_tree.links
        env=nodes.new("ShaderNodeTexEnvironment"); env.image=bpy.data.images.load(path,check_existing=True)
        bg=nodes.get("Background") or nodes.new("ShaderNodeBackground")
        output=nodes.get("World Output") or nodes.new("ShaderNodeOutputWorld")
        links.new(env.outputs["Color"],bg.inputs["Color"]); links.new(bg.outputs["Background"],output.inputs["Surface"])
        context.scene.render.engine="CYCLES" if context.scene.ph_settings.use_cycles else context.scene.render.engine
        self.report({"INFO"},"HDRI connected to World"); return {"FINISHED"}

class PH_OT_pbr(Operator):
    bl_idname="polyhaven.setup_pbr"; bl_label="Build PBR Material"
    def execute(self, context):
        folder=bpy.path.abspath(context.scene.ph_settings.texture_folder)
        if not os.path.isdir(folder): self.report({"ERROR"},"Choose a texture folder"); return {"CANCELLED"}
        files=_images(folder)
        if not files: self.report({"ERROR"},"No supported images found"); return {"CANCELLED"}
        def find(keys):
            return next((p for p in files if any(k in os.path.basename(p).lower() for k in keys)),None)
        mat=bpy.data.materials.new("Poly Haven PBR"); mat.use_nodes=True
        nodes=mat.node_tree.nodes; links=mat.node_tree.links; bsdf=nodes.get("Principled BSDF")
        for keys,socket,colorspace in [
            (("basecolor","base_color","albedo","diffuse","color"),"Base Color","sRGB"),
            (("roughness","rough"),"Roughness","Non-Color"),
            (("metallic","metalness","metal"),"Metallic","Non-Color"),
            (("normal","nor_gl","nor_dx"),"__NORMAL__","Non-Color"),
            (("displacement","height","disp"),"__DISP__","Non-Color")]:
            path=find(keys)
            if not path: continue
            img=bpy.data.images.load(path,check_existing=True); img.colorspace_settings.name=colorspace
            tex=nodes.new("ShaderNodeTexImage"); tex.image=img; tex.label=os.path.basename(path)
            if socket=="__NORMAL__":
                normal=nodes.new("ShaderNodeNormalMap"); links.new(tex.outputs["Color"],normal.inputs["Color"]); links.new(normal.outputs["Normal"],bsdf.inputs["Normal"])
            elif socket=="__DISP__":
                disp=nodes.new("ShaderNodeDisplacement"); links.new(tex.outputs["Color"],disp.inputs["Height"])
                output=next((n for n in nodes if n.type=="OUTPUT_MATERIAL"),None)
                if output: links.new(disp.outputs["Displacement"],output.inputs["Displacement"])
            else: links.new(tex.outputs["Color"],bsdf.inputs[socket])
        obj=context.object
        if obj is None: self.report({"ERROR"},"Select an object first"); return {"CANCELLED"}
        if obj.data.materials: obj.data.materials[0]=mat
        else: obj.data.materials.append(mat)
        self.report({"INFO"},"PBR material created and assigned"); return {"FINISHED"}

class PH_OT_model(Operator):
    bl_idname="polyhaven.import_model"; bl_label="Import Model"
    def execute(self, context):
        path=bpy.path.abspath(context.scene.ph_settings.model_path)
        if not os.path.isfile(path): self.report({"ERROR"},"Choose a model file"); return {"CANCELLED"}
        ext=os.path.splitext(path)[1].lower()
        try:
            if ext==".blend":
                with bpy.data.libraries.load(path,link=False) as (src,dst): dst.objects=list(src.objects)
                for obj in dst.objects:
                    if obj: context.collection.objects.link(obj)
            elif ext==".fbx": bpy.ops.import_scene.fbx(filepath=path)
            elif ext in {".glb",".gltf"}: bpy.ops.import_scene.gltf(filepath=path)
            elif ext==".obj": bpy.ops.wm.obj_import(filepath=path)
            else: self.report({"ERROR"},"Supported: .blend, .fbx, .glb, .gltf, .obj"); return {"CANCELLED"}
        except Exception as exc: self.report({"ERROR"},str(exc)); return {"CANCELLED"}
        self.report({"INFO"},"Model imported"); return {"FINISHED"}

class PH_PT_panel(Panel):
    bl_label="Poly Haven"; bl_idname="PH_PT_panel"; bl_space_type="VIEW_3D"; bl_region_type="UI"; bl_category="Poly Haven"
    def draw(self, context):
        s=context.scene.ph_settings; layout=self.layout
        layout.prop(s,"hdri_path"); layout.prop(s,"use_cycles"); layout.operator("polyhaven.set_hdri")
        layout.separator(); layout.prop(s,"texture_folder"); layout.operator("polyhaven.setup_pbr")
        layout.separator(); layout.prop(s,"model_path"); layout.operator("polyhaven.import_model")
        layout.label(text="Powered by Poly Haven")

classes=(PH_Settings,PH_OT_hdri,PH_OT_pbr,PH_OT_model,PH_PT_panel)
def register():
    for c in classes: bpy.utils.register_class(c)
    bpy.types.Scene.ph_settings=bpy.props.PointerProperty(type=PH_Settings)
def unregister():
    del bpy.types.Scene.ph_settings
    for c in reversed(classes): bpy.utils.unregister_class(c)
if __name__=="__main__": register()

"""Validation helpers for Claude-authored Blender video scene plans."""
from __future__ import annotations
from typing import Any
import math

ALLOWED_OBJECTS={"cube","sphere","plane","cylinder","cone","torus"}
ALLOWED_ENGINES={"BLENDER_EEVEE_NEXT","BLENDER_EEVEE","CYCLES"}
MAX_FRAMES=100000
MAX_RESOLUTION=8192

def validate_scene_spec(spec:dict[str,Any])->dict[str,Any]:
    errors=[]
    if not isinstance(spec,dict): return {"valid":False,"errors":["Scene spec must be a JSON object."]}
    scene=spec.get("scene",{})
    if not isinstance(scene,dict): errors.append("scene must be an object."); scene={}
    fps=scene.get("fps",24); frames=scene.get("frames",120); resolution=scene.get("resolution",[1920,1080])
    if type(fps) is not int or not 1<=fps<=120: errors.append("scene.fps must be an integer from 1 to 120.")
    if type(frames) is not int or not 1<=frames<=MAX_FRAMES: errors.append(f"scene.frames must be 1..{MAX_FRAMES}.")
    if not isinstance(resolution,list) or len(resolution)!=2 or any(type(x) is not int or not 16<=x<=MAX_RESOLUTION for x in resolution):
        errors.append(f"scene.resolution must be [width, height], each 16..{MAX_RESOLUTION}.")
    engine=scene.get("engine","BLENDER_EEVEE_NEXT")
    if not isinstance(engine, str) or engine not in ALLOWED_ENGINES: errors.append("scene.engine must be BLENDER_EEVEE_NEXT, BLENDER_EEVEE or CYCLES.")
    hdri=spec.get("hdri")
    if hdri is not None and (not isinstance(hdri,str) or not hdri.strip()): errors.append("hdri must be a non-empty local file path.")
    objects=spec.get("objects",[])
    if not isinstance(objects,list): errors.append("objects must be a list."); objects=[]
    for i,obj in enumerate(objects):
        if not isinstance(obj,dict): errors.append(f"objects[{i}] must be an object."); continue
        primitive=obj.get("primitive","cube")
        if "model_path" not in obj and (not isinstance(primitive, str) or primitive not in ALLOWED_OBJECTS): errors.append(f"objects[{i}].primitive is unsupported.")
        if "model_path" in obj and (not isinstance(obj["model_path"],str) or not obj["model_path"].strip()): errors.append(f"objects[{i}].model_path must be a local file path.")
        for key in ("location","rotation","scale"):
            value=obj.get(key,[1,1,1] if key=="scale" else [0,0,0])
            if not isinstance(value,list) or len(value)!=3 or any(type(v) not in (int,float) or not math.isfinite(v) for v in value): errors.append(f"objects[{i}].{key} must contain three numbers.")
        material=obj.get("material",{})
        if not isinstance(material,dict): errors.append(f"objects[{i}].material must be an object.")
        elif "textures" in material:
            if not isinstance(material["textures"],dict): errors.append(f"objects[{i}].material.textures must be an object.")
            else:
                for name,path in material["textures"].items():
                    if name not in {"basecolor","roughness","metallic","normal"} or not isinstance(path,str): errors.append(f"objects[{i}].material.textures contains an unsupported map.")
        rig=obj.get("rig",{})
        if not isinstance(rig,dict): errors.append(f"objects[{i}].rig must be an object.")
        elif "pose_keys" in rig and not isinstance(rig["pose_keys"],list): errors.append(f"objects[{i}].rig.pose_keys must be a list.")
        face=obj.get("face",{})
        if not isinstance(face,dict): errors.append(f"objects[{i}].face must be an object.")
        else:
            if "visemes" in face and not isinstance(face["visemes"], list): errors.append(f"objects[{i}].face.visemes must be a list.")
            if "rhubarb_json" in face and (not isinstance(face["rhubarb_json"], str) or not face["rhubarb_json"].strip()): errors.append(f"objects[{i}].face.rhubarb_json must be a non-empty local JSON file path.")
        animation=obj.get("animation",[])
        if not isinstance(animation,list): errors.append(f"objects[{i}].animation must be a list.")
        else:
            for j,key in enumerate(animation):
                if not isinstance(key,dict) or type(key.get("frame")) is not int or key["frame"]<1 or key["frame"]>frames:
                    errors.append(f"objects[{i}].animation[{j}] needs an integer frame within scene.frames.")
                elif any(p in key and (not isinstance(key[p],list) or len(key[p])!=3 or any(type(v) not in (int,float) or not math.isfinite(v) for v in key[p])) for p in ("location","rotation","scale")):
                    errors.append(f"objects[{i}].animation[{j}] transform values must contain three numbers.")
    camera=spec.get("camera",{})
    if not isinstance(camera,dict): errors.append("camera must be an object.")
    render=spec.get("render",{})
    if not isinstance(render,dict): errors.append("render must be an object.")
    output=render.get("output","//renders/final_video") if isinstance(render,dict) else ""
    if not isinstance(output,str) or not output.strip(): errors.append("render.output must be a non-empty path.")
    if isinstance(render,dict):
        device=render.get("device","CPU")
        if not isinstance(device, str) or device not in {"CPU","GPU"}: errors.append("render.device must be CPU or GPU.")
        samples=render.get("samples",64)
        if type(samples) is not int or not 1<=samples<=4096: errors.append("render.samples must be 1..4096.")
    return {"valid":not errors,"errors":errors,"summary":{"object_count":len(objects),"fps":fps,"frames":frames,
        "resolution":resolution,"engine":engine,"hdri_requested":bool(hdri),"output":output,
        "device":render.get("device","CPU") if isinstance(render,dict) else "CPU"}}

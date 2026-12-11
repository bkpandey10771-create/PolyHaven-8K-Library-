"""Validation helpers for Claude-authored Blender video scene plans."""
from __future__ import annotations
from typing import Any

ALLOWED_OBJECTS = {"cube", "sphere", "plane", "cylinder", "cone", "torus"}
ALLOWED_ENGINES = {"BLENDER_EEVEE_NEXT", "CYCLES"}
MAX_FRAMES = 100000
MAX_RESOLUTION = 8192

def validate_scene_spec(spec: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a portable scene JSON before Blender executes it."""
    errors: list[str] = []
    if not isinstance(spec, dict):
        return {"valid": False, "errors": ["Scene spec must be a JSON object."]}
    scene = spec.get("scene", {})
    if not isinstance(scene, dict):
        errors.append("scene must be an object."); scene = {}
    fps = scene.get("fps", 24)
    frames = scene.get("frames", 120)
    resolution = scene.get("resolution", [1920, 1080])
    if not isinstance(fps, int) or not 1 <= fps <= 120: errors.append("scene.fps must be an integer from 1 to 120.")
    if not isinstance(frames, int) or not 1 <= frames <= MAX_FRAMES: errors.append(f"scene.frames must be 1..{MAX_FRAMES}.")
    if not isinstance(resolution, list) or len(resolution) != 2 or any(not isinstance(x, int) or not 16 <= x <= MAX_RESOLUTION for x in resolution):
        errors.append(f"scene.resolution must be [width, height], each 16..{MAX_RESOLUTION}.")
    engine = scene.get("engine", "BLENDER_EEVEE_NEXT")
    if engine not in ALLOWED_ENGINES: errors.append("scene.engine must be BLENDER_EEVEE_NEXT or CYCLES.")
    hdri = spec.get("hdri")
    if hdri is not None and (not isinstance(hdri, str) or not hdri.strip()): errors.append("hdri must be a non-empty local file path.")
    objects = spec.get("objects", [])
    if not isinstance(objects, list): errors.append("objects must be a list."); objects = []
    for i, obj in enumerate(objects):
        if not isinstance(obj, dict): errors.append(f"objects[{i}] must be an object."); continue
        if obj.get("primitive", "cube") not in ALLOWED_OBJECTS: errors.append(f"objects[{i}].primitive is unsupported.")
        for key in ("location", "rotation", "scale"):
            value = obj.get(key, [0, 0, 0] if key != "scale" else [1, 1, 1])
            if not isinstance(value, list) or len(value) != 3 or any(not isinstance(v, (int, float)) for v in value):
                errors.append(f"objects[{i}].{key} must contain three numbers.")
        material = obj.get("material", {})
        if not isinstance(material, dict): errors.append(f"objects[{i}].material must be an object.")
        elif "textures" in material and not isinstance(material["textures"], dict): errors.append(f"objects[{i}].material.textures must be an object of local map paths.")
        animation = obj.get("animation", [])
        if not isinstance(animation, list): errors.append(f"objects[{i}].animation must be a list.")
        else:
            for j, keyframe in enumerate(animation):
                if not isinstance(keyframe, dict) or not isinstance(keyframe.get("frame"), int):
                    errors.append(f"objects[{i}].animation[{j}] needs an integer frame.")
    camera = spec.get("camera", {})
    if not isinstance(camera, dict): errors.append("camera must be an object.")
    render = spec.get("render", {})
    if not isinstance(render, dict): errors.append("render must be an object.")
    output = render.get("output", "//renders/shot") if isinstance(render, dict) else ""
    if not isinstance(output, str) or not output.strip(): errors.append("render.output must be a non-empty path.")
    return {"valid": not errors, "errors": errors, "summary": {
        "object_count": len(objects), "fps": fps, "frames": frames,
        "resolution": resolution, "engine": engine, "hdri_requested": bool(hdri),
        "output": output,
    }}


"""Validation helpers for Claude-authored Blender video scene plans."""
from __future__ import annotations

import math
from typing import Any

ALLOWED_OBJECTS = {"cube", "sphere", "plane", "cylinder", "cone", "torus"}
ALLOWED_ENGINES = {"BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"}
MAX_FRAMES = 100000
MAX_RESOLUTION = 8192


def _vector(value: Any) -> bool:
    return (isinstance(value, list) and len(value) == 3
            and all(type(v) in (int, float) and math.isfinite(v) for v in value))


def _number(value: Any, *, minimum: float | None = None) -> bool:
    return (type(value) in (int, float) and math.isfinite(value)
            and (minimum is None or value >= minimum))


def validate_scene_spec(spec: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    if not isinstance(spec, dict):
        return {"valid": False, "errors": ["Scene spec must be a JSON object."]}

    scene = spec.get("scene", {})
    if not isinstance(scene, dict):
        errors.append("scene must be an object.")
        scene = {}
    fps = scene.get("fps", 24)
    frames = scene.get("frames", 120)
    frame_start = scene.get("frame_start", 1)
    resolution = scene.get("resolution", [1920, 1080])
    if type(fps) is not int or not 1 <= fps <= 120:
        errors.append("scene.fps must be an integer from 1 to 120.")
    if type(frames) is not int or not 1 <= frames <= MAX_FRAMES:
        errors.append(f"scene.frames must be 1..{MAX_FRAMES}.")
    if type(frame_start) is not int or not 1 <= frame_start <= MAX_FRAMES:
        errors.append(f"scene.frame_start must be 1..{MAX_FRAMES}.")
    elif type(frames) is int and frame_start > frames:
        errors.append("scene.frame_start must not exceed scene.frames.")
    if (not isinstance(resolution, list) or len(resolution) != 2
            or any(type(x) is not int or not 16 <= x <= MAX_RESOLUTION for x in resolution)):
        errors.append(f"scene.resolution must be [width, height], each 16..{MAX_RESOLUTION}.")
    engine = scene.get("engine", "BLENDER_EEVEE_NEXT")
    if not isinstance(engine, str) or engine not in ALLOWED_ENGINES:
        errors.append("scene.engine must be BLENDER_EEVEE_NEXT, BLENDER_EEVEE or CYCLES.")

    hdri = spec.get("hdri")
    if hdri is not None and (not isinstance(hdri, str) or not hdri.strip()):
        errors.append("hdri must be a non-empty local file path.")

    objects = spec.get("objects", [])
    if not isinstance(objects, list):
        errors.append("objects must be a list.")
        objects = []
    for i, obj in enumerate(objects):
        prefix = f"objects[{i}]"
        if not isinstance(obj, dict):
            errors.append(f"{prefix} must be an object.")
            continue
        primitive = obj.get("primitive", "cube")
        if "model_path" not in obj and (not isinstance(primitive, str) or primitive not in ALLOWED_OBJECTS):
            errors.append(f"{prefix}.primitive is unsupported.")
        if "model_path" in obj and (not isinstance(obj["model_path"], str) or not obj["model_path"].strip()):
            errors.append(f"{prefix}.model_path must be a local file path.")
        for key in ("location", "rotation", "scale"):
            value = obj.get(key, [1, 1, 1] if key == "scale" else [0, 0, 0])
            if not _vector(value):
                errors.append(f"{prefix}.{key} must contain three finite numbers.")

        material = obj.get("material", {})
        if not isinstance(material, dict):
            errors.append(f"{prefix}.material must be an object.")
        else:
            for key in ("metallic", "roughness"):
                if key in material and (not _number(material[key], minimum=0) or material[key] > 1):
                    errors.append(f"{prefix}.material.{key} must be a finite number from 0 to 1.")
            if "base_color" in material:
                color = material["base_color"]
                if (not isinstance(color, list) or len(color) != 4
                        or any(not _number(channel, minimum=0) or channel > 1 for channel in color)):
                    errors.append(f"{prefix}.material.base_color must contain four finite channels from 0 to 1.")
            if "textures" in material:
                textures = material["textures"]
                if not isinstance(textures, dict):
                    errors.append(f"{prefix}.material.textures must be an object.")
                else:
                    for name, path in textures.items():
                        if name not in {"basecolor", "roughness", "metallic", "normal"} or not isinstance(path, str) or not path.strip():
                            errors.append(f"{prefix}.material.textures contains an unsupported map or empty path.")

        rig = obj.get("rig", {})
        if not isinstance(rig, dict):
            errors.append(f"{prefix}.rig must be an object.")
        elif any(key in rig and type(rig[key]) is not bool for key in ("generate_rigify", "bind_meshes")):
            errors.append(f"{prefix}.rig.generate_rigify and bind_meshes must be booleans.")
        elif "action_name" in rig and (not isinstance(rig["action_name"], str) or not rig["action_name"].strip()):
            errors.append(f"{prefix}.rig.action_name must be a non-empty string.")
        elif "pose_keys" in rig:
            pose_keys = rig["pose_keys"]
            if not isinstance(pose_keys, list):
                errors.append(f"{prefix}.rig.pose_keys must be a list.")
            else:
                for j, key in enumerate(pose_keys):
                    p = f"{prefix}.rig.pose_keys[{j}]"
                    if not isinstance(key, dict) or type(key.get("frame")) is not int or not 1 <= key["frame"] <= frames if type(frames) is int else True:
                        errors.append(f"{p} needs an integer frame within scene.frames.")
                        continue
                    bones = key.get("bones", {})
                    if not isinstance(bones, dict):
                        errors.append(f"{p}.bones must be an object.")
                        continue
                    for bone_name, pose in bones.items():
                        if not isinstance(bone_name, str) or not bone_name.strip() or not isinstance(pose, dict):
                            errors.append(f"{p}.bones entries must map non-empty names to objects.")
                            continue
                        for prop in ("location", "rotation", "scale"):
                            if prop in pose and not _vector(pose[prop]):
                                errors.append(f"{p}.bones[{bone_name}].{prop} must contain three finite numbers.")

        face = obj.get("face", {})
        if not isinstance(face, dict):
            errors.append(f"{prefix}.face must be an object.")
        else:
            if "visemes" in face:
                visemes = face["visemes"]
                if not isinstance(visemes, list):
                    errors.append(f"{prefix}.face.visemes must be a list.")
                else:
                    for j, key in enumerate(visemes):
                        if not isinstance(key, dict) or type(key.get("frame")) is not int or not 1 <= key["frame"] <= frames if type(frames) is int else True:
                            errors.append(f"{prefix}.face.visemes[{j}] needs an integer frame within scene.frames.")
                            continue
                        weights = key.get("weights", {})
                        if not isinstance(weights, dict) or any(not isinstance(name, str) or not _number(value, minimum=0) or value > 1 for name, value in weights.items()):
                            errors.append(f"{prefix}.face.visemes[{j}].weights must map names to finite values from 0 to 1.")
            if "rhubarb_json" in face and (not isinstance(face["rhubarb_json"], str) or not face["rhubarb_json"].strip()):
                errors.append(f"{prefix}.face.rhubarb_json must be a non-empty local JSON file path.")
            if "rhubarb_map" in face:
                mapping = face["rhubarb_map"]
                if not isinstance(mapping, dict) or any(not isinstance(k, str) or not isinstance(v, str) or not v.strip() for k, v in mapping.items()):
                    errors.append(f"{prefix}.face.rhubarb_map must map string cue names to non-empty shape-key names.")

        animation = obj.get("animation", [])
        if not isinstance(animation, list):
            errors.append(f"{prefix}.animation must be a list.")
        else:
            for j, key in enumerate(animation):
                if not isinstance(key, dict) or type(key.get("frame")) is not int or not 1 <= key["frame"] <= frames if type(frames) is int else True:
                    errors.append(f"{prefix}.animation[{j}] needs an integer frame within scene.frames.")
                    continue
                for prop in ("location", "rotation", "scale"):
                    if prop in key and not _vector(key[prop]):
                        errors.append(f"{prefix}.animation[{j}].{prop} must contain three finite numbers.")

    camera = spec.get("camera", {})
    if not isinstance(camera, dict):
        errors.append("camera must be an object.")
    else:
        for prop in ("location", "target"):
            if prop in camera and not _vector(camera[prop]):
                errors.append(f"camera.{prop} must contain three finite numbers.")
        if "lens" in camera and not _number(camera["lens"], minimum=0.001):
            errors.append("camera.lens must be a positive finite number.")
        camera_keys = camera.get("animation", [])
        if not isinstance(camera_keys, list):
            errors.append("camera.animation must be a list.")
        else:
            for j, key in enumerate(camera_keys):
                if not isinstance(key, dict) or type(key.get("frame")) is not int or not 1 <= key["frame"] <= frames if type(frames) is int else True:
                    errors.append(f"camera.animation[{j}] needs an integer frame within scene.frames.")
                    continue
                for prop in ("location", "target"):
                    if prop in key and not _vector(key[prop]):
                        errors.append(f"camera.animation[{j}].{prop} must contain three finite numbers.")
        dof = camera.get("dof", {})
        if not isinstance(dof, dict):
            errors.append("camera.dof must be an object.")
        else:
            if "enabled" in dof and type(dof["enabled"]) is not bool:
                errors.append("camera.dof.enabled must be a boolean.")
            if "fstop" in dof and not _number(dof["fstop"], minimum=0.001):
                errors.append("camera.dof.fstop must be a positive finite number.")

    lighting = spec.get("lighting", {})
    if not isinstance(lighting, dict):
        errors.append("lighting must be an object.")
    else:
        if "key_location" in lighting and not _vector(lighting["key_location"]):
            errors.append("lighting.key_location must contain three finite numbers.")
        if "add_key_light" in lighting and type(lighting["add_key_light"]) is not bool:
            errors.append("lighting.add_key_light must be a boolean.")
        for prop in ("key_energy", "key_size", "hdri_strength"):
            if prop in lighting and not _number(lighting[prop], minimum=0 if prop != "key_size" else 0.001):
                errors.append(f"lighting.{prop} must be a finite non-negative number.")

    render = spec.get("render", {})
    if not isinstance(render, dict):
        errors.append("render must be an object.")
        render = {}
    output = render.get("output", "//renders/final_video")
    if not isinstance(output, str) or not output.strip():
        errors.append("render.output must be a non-empty path.")
    device = render.get("device", "CPU")
    if not isinstance(device, str) or device not in {"CPU", "GPU"}:
        errors.append("render.device must be CPU or GPU.")
    samples = render.get("samples", 64)
    if type(samples) is not int or not 1 <= samples <= 4096:
        errors.append("render.samples must be 1..4096.")
    percentage = render.get("resolution_percentage", 100)
    if type(percentage) is not int or not 1 <= percentage <= 100:
        errors.append("render.resolution_percentage must be an integer from 1 to 100.")
    for prop in ("denoise", "motion_blur", "save_blend"):
        if prop in render and type(render[prop]) is not bool:
            errors.append(f"render.{prop} must be a boolean.")
    for prop in ("blend_output",):
        if prop in render and (not isinstance(render[prop], str) or not render[prop].strip()):
            errors.append(f"render.{prop} must be a non-empty path.")

    return {
        "valid": not errors,
        "errors": errors,
        "summary": {
            "object_count": len(objects), "fps": fps, "frames": frames,
            "resolution": resolution, "engine": engine,
            "hdri_requested": bool(hdri), "output": output, "device": device,
        },
    }

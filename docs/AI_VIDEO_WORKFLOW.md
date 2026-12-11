# Claude AI 3D Video Production Workflow

This repository now includes a portable scene-plan validator and a Blender background-render script. Claude authors a JSON scene plan; the Poly Haven MCP tools discover/download the required released assets; Blender consumes the local asset paths and builds/renders the scene.

## Production loop
1. Ask Claude for the storyboard, shot list, art direction, camera plan, object list, animation beats, lighting mood, and output format.
2. Claude searches Poly Haven via `search_assets`, inspects candidates via `inspect_asset`, and downloads only approved HDRIs/textures/models via `download_asset`.
3. Claude writes a scene plan based on `production/scene.template.json`; all HDRI and texture paths must point to files actually downloaded in the Blender runtime.
4. Validate the JSON with `validate_scene_spec` MCP tool.
5. Run Blender where it is installed: `blender -b --python blender_scripts/build_video_scene.py -- --spec /path/to/scene.json`.
6. Review the render, fix scene/material/camera issues, and render again.

## Current builder capabilities
- Creates primitive mesh objects (cube, sphere, plane, cylinder, cone, torus).
- Creates Principled BSDF materials with base color, roughness, metallic and normal maps.
- Applies a local HDRI to World lighting and reflections, plus optional area key light.
- Creates a camera and keyframed location/rotation/scale animation.
- Configures resolution, FPS, frame range, Eevee Next or Cycles, AgX, and H.264 MP4 output.
- Saves a .blend project and renders an animation.

## Current limits — do not overclaim
- The builder does not generate sophisticated characters, rigging, lip-sync, cloth/hair simulation, motion capture, automatic story understanding, or production-grade camera tracking.
- It does not run Blender in this GitHub repository or in Claude.ai. Blender must be installed on a reachable machine/runner with adequate CPU/GPU, memory, and disk.
- This is not yet a hosted render farm or a remote MCP endpoint. Android alone cannot run Blender background rendering.
- The current builder makes a new 3D scene; it does not automatically composite a tracked 3D object into arbitrary existing footage.
- HDRI and texture paths must be local paths accessible to the Blender process. The asset downloader and render runtime must share storage or transfer files explicitly.
- Render performance depends on hardware. 4K/60 FPS is a target configuration, not a guarantee on free cloud resources.

## Scene plan
Use `production/scene.template.json` as the starting point. Validate it before rendering. For complex productions, author one scene plan per shot and render shots separately.

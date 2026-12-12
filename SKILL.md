---
name: polyhaven-library
description: Search, inspect, filter, compare, and download Poly Haven HDRIs, PBR textures, and 3D models; build Claude-directed Blender videos with character animation, lip sync and FFmpeg postproduction.
---

# Poly Haven Library and 3D video production

Always credit assets: **Powered by Poly Haven**.

## Asset workflow
1. Search with `search_assets`; inspect with `inspect_asset`.
2. Prefer exact 8K; otherwise use highest available resolution and disclose fallback.
3. Download selected assets and API-provided dependencies. Never invent file URLs.
4. Never bulk-download without explicit user confirmation.

## Claude models and video workflow
Haiku, Sonnet and Opus use the same workflow. Claude plans and authors scene specs; Blender renders; FFmpeg edits. Claude is not the renderer.
1. Write a storyboard, shot list, acting beats, camera, lighting, animation, audio and edit plan.
2. Select Poly Haven HDRIs/PBR maps/models and download them to paths accessible by Blender.
3. Build scene JSON from `production/scene.template.json` or `production/character.template.json`.
4. Validate with `validate_video_scene_plan(scene_spec)`.
5. Render with `blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json --device CPU`; GPU only on a configured supported runner.

## Character rigging and lip sync
- Existing rig: use `rig.action_name` for an imported Blender action or `rig.pose_keys` for keyed bone rotations/locations/scales.
- Rigify: use a fitted human metarig contained in the imported model, then `rig.generate_rigify=true`, `rig.metarig_object`, `rig.bind_meshes=true`. Rigify does not automatically fit a skeleton to an arbitrary mesh; fitting and weight cleanup may be needed.
- Lip sync: create facial shape keys on the mesh; generate timing with external Rhubarb Lip Sync CLI; set `face.rhubarb_json` and map Rhubarb mouth shapes to actual shape-key names using `face.rhubarb_map`. The repo keys these shapes by frame. It does not generate shape keys or transcribe/align speech on its own.

## Sound design and editing
Use `production/edit.template.json` and run `python blender_scripts/edit_video.py --spec edit.json`. The editor joins clips with hard cuts, applies output size/FPS, burns SRT captions, fades, mixes user-provided voice/music/SFX, ducks music under voice, loudness-normalizes and exports H.264/AAC. It does not compose music or synthesize voice-over.

## MCP tools
- search_assets
- inspect_asset
- get_asset_taxonomy
- get_category_counts
- find_similar_assets
- download_asset
- bulk_download_assets (explicit confirmation required)
- validate_video_scene_plan

## Hardware and honesty
- GitHub Actions runs a small CPU Blender render plus FFmpeg audio/edit smoke test.
- GPU workflow requires a self-hosted runner labelled `self-hosted, linux, blender, gpu` with supported GPU drivers. No runner is provisioned by this repo; never claim GPU runtime is available until a GPU job actually succeeds.
- Never claim a video completed unless the workflow produced a verified MP4 artifact.
- Complex character fitting, mocap, cloth/hair, advanced compositing and human editorial review remain separate tasks.

## Full cloud Blender control
When a remote Blender MCP connector is available, use it to operate Blender directly in the cloud; do not tell the user to install Blender locally. First call `get_blender_capabilities` and `inspect_blender_scene`. Use `list_blender_operators` to discover operators and `execute_blender_python` for the full installed `bpy` API. This enables the whole Blender feature surface supported by that runtime: modeling, sculpting, UVs, materials/shader nodes, geometry nodes, rigging, animation, constraints, simulations, cameras, lighting, compositing, import/export, and rendering. Use `save_blender_project` and `list_blender_workspace` to manage outputs. Never claim unavailable add-ons, GPU devices, or unsupported features are installed. The Colab notebook must be running and the remote connector configured; free GPU/session access is not guaranteed. Export outputs before the temporary runtime ends.
The cloud MCP endpoint also includes Poly Haven tools prefixed `polyhaven_`. Use these to search, inspect and download the selected HDRI, texture and model directly into the cloud workspace, then use Blender Python to import and configure them. The entire Poly Haven binary collection is not prebundled.
Use `write_workspace_file` to transfer user-provided assets into the cloud workspace in chunks (max 4 MiB per call); use `read_workspace_file_chunk` to retrieve `.blend`, image, or video output in chunks (max 2 MiB per call). Use workspace-relative paths only and preserve the exact byte order across chunks.
Use `list_blender_addons` to check what is actually installed and `enable_blender_addon` only for an available module. Never claim every third-party add-on is preinstalled; verify the runtime first.


## PBR material construction details
- Base Color/Albedo: sRGB → Principled BSDF Base Color.
- Roughness, Metallic, Ambient Occlusion, Normal and Height/Displacement: Non-Color data.
- Normal: Image Texture → Normal Map node → Principled BSDF Normal.
- Height: use a Displacement node when the render engine/material setup supports it; otherwise use a controlled Bump node. Do not treat a height map as a normal map.
- AO may be combined with Base Color only when appropriate; do not multiply it blindly if the material already contains baked shading.
- Inspect actual filenames/map names before connecting nodes; map availability varies by asset.

## HDRI lighting details
Load the downloaded .hdr or .exr into an Environment Texture node, connect it to World Background and then World Output. Use non-color scene-linear handling as appropriate for the HDR format, adjust strength and Z rotation to match the shot, and keep the original downloaded resolution. Do not replace an unclipped HDRI with a preview JPEG for final lighting.

## Complete public mirror
The repository includes `scripts/mirror_all.py` and `notebooks/colab_full_polyhaven_mirror.ipynb`. The mirror includes every file URL exposed by the public API at run time, all available formats/resolutions and API-provided dependencies. Start with a small `--limit 2` test, then run the full mirror to external storage. It writes catalog snapshots and a resumable `mirror-manifest.json` and verifies MD5 hashes. The complete run can require substantial storage and bandwidth. It cannot bypass key-gated early access, staging assets, removed files or API-unavailable items.

## GitHub vs. live execution
A GitHub URL lets Claude read instructions/source; it does not itself run Python, transfer binary files, or operate Blender. Live asset search/download in Claude.ai/mobile requires a running remote HTTPS MCP server and a configured authenticated connector. The Colab route is temporary and user-started; a stable endpoint requires a separately hosted always-on service.


## No-server requirement
Never direct this user to configure VPS, Docker, Railway, Colab, tunnels, remote MCP, or cloud servers. Treat this repository as a Claude-readable skill/reference library.
Use only the tools actually available in the current Claude session to search the official Poly Haven catalogue and provide verified official download links. Verify formats, resolutions, and model dependencies. Do not claim repo access alone enables Python execution, binary downloads into Blender, or Blender control. If those capabilities are absent, state the limitation honestly. A full binary mirror is not suitable for ordinary Git storage.

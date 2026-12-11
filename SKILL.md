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

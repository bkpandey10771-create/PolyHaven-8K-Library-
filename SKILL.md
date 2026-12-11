---
name: polyhaven-library
description: Search, inspect, filter, compare, and download Poly Haven HDRIs, PBR textures, and 3D models; build Claude-authored Blender 3D videos.
---

# Poly Haven Library and Blender video production

Always credit assets: **Powered by Poly Haven**.

## Asset workflow
1. Search using `search_assets`; filter by type/category/tag.
2. Inspect using `inspect_asset` before downloading.
3. Prefer exact 8K; otherwise use highest available resolution and disclose fallback.
4. Use `download_asset` for selected assets and their API-provided dependencies.
5. Never bulk-download without explicit user confirmation. Never invent file URLs.

## Video workflow (Haiku, Sonnet, Opus)
Claude is the director/planner/code author; Blender is the renderer. All Claude model tiers use the same workflow and JSON schema. Opus is not a video-generation engine.
1. Create a storyboard and shot-by-shot production plan.
2. Select Poly Haven HDRIs, PBR maps and suitable models. Download to a path accessible by Blender.
3. Write a scene JSON based on `production/scene.template.json`. Use local `model_path` for GLB/GLTF/FBX/OBJ/STL or primitive objects.
4. Validate with `validate_video_scene_plan(scene_spec)`.
5. Render with `blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json --device CPU`; on a configured supported GPU use `--device GPU`.
6. Review the MP4 and .blend, then iterate.

## MCP tools
- search_assets
- inspect_asset
- get_asset_taxonomy
- get_category_counts
- find_similar_assets
- download_asset
- bulk_download_assets (requires explicit confirmation)
- validate_video_scene_plan

## Hardware and honesty
- GitHub Actions CPU render workflow creates a small real MP4 and uploads it as an artifact.
- GPU render workflow requires a self-hosted runner with labels `self-hosted, linux, blender, gpu` and working drivers. GitHub-hosted runners do not guarantee GPUs.
- CPU rendering is the fallback; performance depends on scene complexity and available time.
- This is not text-to-video AI. Complex character rigging, lip-sync, cloth/hair, mocap, advanced compositing and sound editing need further tools and work.
- Never claim a render completed without checking the workflow and MP4 artifact.

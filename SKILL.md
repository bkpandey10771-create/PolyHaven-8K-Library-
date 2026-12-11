---
name: polyhaven-library
description: Search, inspect, filter, compare, and download Poly Haven HDRIs, PBR textures, and 3D models.
---

# Poly Haven Library

Use the official Poly Haven API integration. Always credit assets: **Powered by Poly Haven**.

## Workflow
1. Use `search_assets` for semantic or keyword search; filter by type, category, tag and sort.
2. Use `get_asset_taxonomy` and `get_category_counts` to discover the current category tree and available attributes.
3. Use `inspect_asset` before downloading; it returns metadata, available file variants, sizes, checksums and dependencies.
4. Default file selection prefers exact 8K, otherwise the highest labelled resolution. Use `all_variants=true` only when requested.
5. Use `find_similar_assets` to find alternatives to a chosen asset.
6. Download models with API-provided dependencies. Never invent file URLs.
7. Explain storage and bandwidth implications before bulk downloads. The bulk tool requires `confirm_large_download=true` as a safeguard.
8. Early-access file URLs require an eligible key in `POLYHAVEN_API_KEY`; never request secrets in chat or commit them.
9. Blender add-on supports local HDRI world setup, local PBR map node setup, and local model import. It does not itself provide a running Blender instance.
10. Do not claim remote Claude MCP access until a remote HTTPS server is actually deployed and connected.
11. Follow Poly Haven's live API User-Agent and visible credit requirements.

## MCP tools
- `search_assets(query, asset_type, limit, category, tag, sort)`
- `inspect_asset(asset_id, all_variants)`
- `get_asset_taxonomy(asset_type)`
- `get_category_counts(asset_type)`
- `find_similar_assets(asset_id, limit)`
- `download_asset(asset_id, output_directory, all_variants)`
- `bulk_download_assets(asset_type, output_directory, all_variants, confirm_large_download, limit)`\n- `validate_video_scene_plan(scene_spec)`

## Important limits
This repository is an API client and workflow tool, not a mirror of all Poly Haven binary files. Staging assets are not exposed by the public API. Not every asset has 8K. For models, 8K describes texture resolution, not mesh polygon count. Public early-access metadata does not imply downloadable files without an eligible key.


## Claude-driven 3D video production
For a new 3D animated video, do not stop at finding assets:
1. Plan shots, story beats, camera, objects, lighting mood, animation, FPS and output resolution.
2. Search/select Poly Haven HDRIs and PBR maps; inspect exact file variants before download.
3. Download approved assets and use only confirmed local paths in the Blender scene plan.
4. Create a JSON scene plan using `production/scene.template.json`.
5. Call `validate_video_scene_plan` before rendering.
6. Where Blender is installed, run `blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json`.
7. Review frames/render output and iterate; never claim a render completed unless the runtime confirms it.

The included builder supports basic mesh primitives, Principled PBR maps, HDRI world lighting, camera setup, transform keyframes, Eevee/Cycles selection and H.264 animation output. See `docs/AI_VIDEO_WORKFLOW.md` for limitations and the full workflow.

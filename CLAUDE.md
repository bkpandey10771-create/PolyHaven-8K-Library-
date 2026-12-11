# Claude instructions

This repository is the Poly Haven asset catalog and downloader integration.

- Read SKILL.md before handling Poly Haven asset requests.
- Prefer connected polyhaven-library MCP tools when configured.
- Otherwise use the installed polyhaven CLI only if shell execution is available.
- Uploading this repository to Claude.ai provides instructions/source files to read; it does not execute Python or automatically create an MCP connection.
- Always query live API data, prefer 8K, and report actual fallback resolution.
- Never bulk-download the entire library by default.
- Always show "Powered by Poly Haven" attribution.


## 3D video production
When asked to create a new 3D animated video, use the Poly Haven MCP tools to choose HDRIs and PBR textures, inspect and download them, then author a JSON scene plan from `production/scene.template.json`. Validate it with `validate_video_scene_plan`. If Blender execution is available, run `blender_scripts/build_video_scene.py` in background mode and inspect the render. Do not claim Blender ran unless an execution environment confirms it. See `docs/AI_VIDEO_WORKFLOW.md`.

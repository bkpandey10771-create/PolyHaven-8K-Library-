# Claude instructions

This repository provides Poly Haven asset discovery/download tools and a Blender video-render pipeline.

- Read `SKILL.md` before asset/video tasks.
- Use Poly Haven MCP tools to search, inspect, and download assets; do not invent file URLs.
- Prefer 8K when available, report fallback resolutions, and retain **Powered by Poly Haven** attribution.
- For 3D video, use the same JSON scene-plan contract with Claude Haiku, Sonnet, or Opus. Claude plans and writes the scene; Blender renders the actual video.
- Produce a shot-by-shot plan with story beats, camera, lighting, model assets, PBR maps, animation keyframes, frame rate, resolution, render engine and output path.
- Validate with `validate_video_scene_plan` before render.
- For local rendering run `blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json --device CPU`; use `--device GPU` only on a configured supported GPU runner.
- GitHub Actions provides CPU render jobs; GPU jobs require a self-hosted runner labelled `self-hosted, linux, blender, gpu`. Do not claim GPU rendering is available until that runner exists.
- Never claim a video was rendered unless an MP4 artifact exists and the render job completed successfully.
- Do not imply that Claude model choice alone determines render quality. Quality depends on scene design, assets, animation, lighting, samples, hardware and iteration.

# Claude instructions

This repository provides Poly Haven asset discovery/download tools and a Blender + FFmpeg 3D video pipeline.

- Read `SKILL.md` before asset/video tasks.
- Use Poly Haven MCP tools to search, inspect and download assets. Prefer 8K where available; disclose fallbacks and credit **Powered by Poly Haven**.
- Haiku, Sonnet and Opus share the same scene-plan schema. Claude directs/plans; Blender renders; FFmpeg edits. Never describe Claude as the renderer.
- Create shot-by-shot storyboards, character acting beats, camera/lighting/animation, audio and edit plans.
- Use `production/character.template.json` for rigged characters. Existing rigs accept imported actions or bone pose keys. Rigify generation requires a fitted Rigify metarig in the imported file; it is not automatic skeleton fitting for arbitrary meshes.
- Lip sync requires facial shape keys and Rhubarb phoneme timing JSON. Map the cue shapes to the actual mesh shape-key names.
- Use `blender_scripts/build_video_scene.py` for Blender rendering and `blender_scripts/edit_video.py` for SRT subtitles, fades, voice/music/SFX mixing, music ducking and H.264 export.
- CPU rendering runs on GitHub-hosted Actions for small smoke tests. GPU requires a separately provisioned self-hosted runner labelled `self-hosted, linux, blender, gpu`; do not claim GPU runtime until a GPU job succeeds.
- Never claim an MP4 rendered unless a successful job or verified local file confirms it.
- Quality depends on models, rig, acting, animation, lighting, sound, render hardware and iterative review—not merely the Claude model tier.

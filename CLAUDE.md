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

## Cloud Blender execution
- If the Cloud Blender remote MCP connector is present, Claude must operate the real cloud Blender runtime directly; user does not need Blender installed locally.
- Start with `get_blender_capabilities` and `inspect_blender_scene`; discover operators with `list_blender_operators`; use `execute_blender_python` for Blender's full available `bpy` API and `run_blender_operator` for direct operators.
- This exposes the installed Blender build's features, not a promise that every add-on, simulation backend, or GPU feature is available. Check capabilities before relying on them.
- Save and export .blend/renders before the Colab session ends. The user must start the cloud notebook and configure the authenticated remote MCP connector once; a GitHub repo alone cannot host Blender.
- Never expose or commit the remote bearer token. Free GPU access and runtime duration are not guaranteed.
- The cloud remote MCP endpoint also provides `polyhaven_*` tools; use them to search/inspect/download official assets into the cloud workspace before using Blender.

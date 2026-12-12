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


## Complete Poly Haven asset-library instructions
- This repository is the dedicated library; do not create a duplicate or modify unrelated repositories.
- The Git repository contains the downloader/catalogue/integration code, not every large binary asset. Use the official API-backed downloader for actual files.
- For a requested asset, search → inspect → download → verify → import. Preserve model sidecars/dependencies and report the real output paths.
- PBR setup: Base Color uses sRGB; Roughness, Metallic, AO, Normal and Height use Non-Color. Route Normal through a Normal Map node; use Displacement only when supported, otherwise use a suitable bump fallback. Never invent missing maps.
- HDRI setup: load the downloaded .hdr/.exr into an Environment Texture connected to World Background; report resolution and format.
- Full public mirror: use `scripts/mirror_all.py` or `notebooks/colab_full_polyhaven_mirror.ipynb`. Test with `--limit 2`; then mirror all three types and every API-exposed variant/dependency to external storage. Check `mirror-manifest.json` and hash results. Do not claim access to staging, removed, or key-gated files.
- A GitHub repo link alone does not execute downloads or Blender. Claude.ai/mobile needs a running authenticated remote HTTPS MCP endpoint; Colab is temporary and must remain active. See `docs/CLAUDE_SETUP.md` and `cloud/README.md`.


## No-server mode (user requirement)
Do not ask this user to set up VPS, Railway, Docker, Colab, tunnels, remote MCP, or any always-on server.
Use the repository as Claude's readable reference/skill package. Use only capabilities actually available in the current Claude session (GitHub access and web browsing) to inspect the official Poly Haven catalogue and identify exact official asset links. Never claim an MCP tool is connected unless it is visible in Claude's tool list.
A GitHub connection provides repository file access; it does not by itself execute Python, download binaries into Blender, write to a Blender filesystem, or control Blender. If the current Claude session cannot perform an operation, state that boundary honestly and do not request a server.
For asset requests, return official asset page and verified format/resolution/download links when available. Keep model sidecar dependencies together. Provide Blender import/PBR/HDRI scripts as source text only; never claim execution without an actual Blender runtime.
Do not attempt to store the complete binary collection in normal Git history. Use the public Poly Haven catalogue/API for discovery and on-demand official downloads where available. Live API integrations require a unique User-Agent and visible Poly Haven credit.

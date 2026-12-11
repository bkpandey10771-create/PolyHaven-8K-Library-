# Claude AI 3D video production

## Roles: Claude vs Blender vs FFmpeg
Claude Haiku, Sonnet and Opus use the same repository workflow and scene JSON contract. Claude is the creative director/planner and code author; Blender creates 3D frames and FFmpeg performs final editing/audio mix. None of the Claude tiers is itself a video renderer. Opus can provide a more detailed plan, but output quality depends on the assets, rig, animation, lighting, render settings and review iterations.

## Character rigging and facial animation
- For a character already rigged in FBX/GLB/Blend, import the model and set `rig.action_name` to an imported Blender action, or provide `rig.pose_keys` with bone names and transform keys.
- The builder can generate a Rigify control rig when the imported file contains a correctly fitted Rigify human metarig armature. Set `rig.generate_rigify=true`, `rig.metarig_object` and optionally `rig.bind_meshes=true` to attempt automatic skin weights. This is not automatic skeleton fitting for arbitrary unrigged meshes: a metarig must be fitted to the character first, and complex topology may need manual weight cleanup.
- For speech lip-sync, add facial shape keys to the character mesh (for example `viseme_A` through `viseme_F` and `viseme_rest`). Generate phoneme timing JSON from the voice track with Rhubarb Lip Sync (`rhubarb -f json -o audio/voiceover.rhubarb.json audio/voiceover.wav`), then set `face.rhubarb_json` and `face.rhubarb_map`. The builder keys the mapped shape keys on the scene timeline. The Rhubarb executable is an external dependency and is not installed by this repository. If no facial shape keys or timing file exist, lip-sync cannot be fabricated.
- Example: `production/character.template.json`. Bone names and shape-key names must match the imported character exactly.

## Animation, rendering and asset workflow
1. Ask Claude to create a shot-by-shot storyboard, character performance beats, camera moves, lighting, sound and edit plan.
2. Search Poly Haven with MCP, inspect HDRIs/textures/models and download selected files to storage visible to Blender.
3. Author scene JSON using `production/scene.template.json` or `production/character.template.json`. Model paths, texture paths and HDRI paths must be real local paths.
4. Call `validate_video_scene_plan` before rendering.
5. Render using `blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json --device CPU`; use `--device GPU` only on a configured supported Cycles GPU.
6. Build an edit spec from `production/edit.template.json`, then run `python blender_scripts/edit_video.py --spec production/edit.template.json`.

The editor can join multiple clips with hard cuts, scale/pad and set FPS, burn SRT subtitles, add fade in/out, mix voice-over/music/SFX, duck music under voice, loudness-normalize and export H.264/AAC MP4. Audio files and subtitle timing are supplied by the user/production workflow; this tool does not synthesize a voice, compose original music, or transcribe speech automatically.

## Rendering from GitHub Actions
The **Blender render test and on-demand video render** workflow runs a real small headless Blender CPU render, creates synthetic test audio, executes the FFmpeg editor and verifies that the final MP4 has video and audio streams. The MP4 and .blend are uploaded as a short-lived Actions artifact when the run succeeds.

For GPU rendering, the repository includes [a Colab GPU notebook](../notebooks/colab_blender_gpu.ipynb). Open it in Google Colab, connect a GPU runtime if one is offered, upload a ZIP containing `scene.json` and its referenced assets, and run the cells. Free GPU availability and session duration depend on Colab quotas and may be unavailable. Alternatively, manually dispatch GitHub Actions with `compute=gpu`; that requires your own self-hosted runner labelled `self-hosted, linux, blender, gpu`. No GPU is provisioned by this repository, and neither route is guaranteed to provide free GPU time.

## Quality and limitations
- Supported pipeline: Poly Haven HDRI/PBR assets, local model import, Rigify metarig-based rig generation/automatic weight attempt, imported actions, pose keyframes, shape-key visemes, camera DOF/motion blur, Eevee/Cycles, H.264, SRT subtitles and FFmpeg audio mix/edit.
- Complex character topology, facial shape-key creation, fitting the metarig, weight painting, mocap, cloth/hair simulation, advanced compositing, bespoke sound design and editorial judgement still need suitable assets, dedicated tools and human/AI iteration.
- CPU GitHub Actions rendering is a smoke test, not a free production render farm; long 4K/60 FPS projects may exceed runtime/storage limits. GPU requires your own compatible runner or a paid compute provider.
- Keep Poly Haven attribution visible in the project/video description: **Powered by Poly Haven**.

## Operate Blender remotely from Claude
For Android/PC/laptop without a local Blender install, use the authenticated cloud MCP runtime described in [cloud/README.md](../cloud/README.md) and the [Colab notebook](https://colab.research.google.com/github/bkpandey10771-create/PolyHaven-8K-Library-/blob/main/notebooks/colab_blender_remote_mcp.ipynb). Claude can then call the full Blender Python API remotely, inspect scenes, discover operators, edit, save and render. The cloud VM—not the user's device—runs Blender. The notebook session must stay active; GPU is conditional and free sessions can disconnect. Download/export outputs before the session ends. A repo upload alone is not a running Blender service.

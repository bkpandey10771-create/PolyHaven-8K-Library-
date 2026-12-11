# Claude AI 3D video production

## What the models do
Claude Haiku, Sonnet and Opus are interchangeable creative/planning agents, not video render engines. Use the same repository instructions and scene-plan schema with any of them. Opus may be used for detailed story and shot planning; Sonnet/Haiku can produce or revise plans more quickly. The actual image sequence and MP4 are rendered by Blender.

## End-to-end workflow
1. Ask Claude to create a complete storyboard, shot list, art direction, camera plan, animation beats, sound/editing plan and output spec.
2. Search Poly Haven with MCP, inspect candidate HDRIs/textures/models and download the selected files into storage visible to Blender.
3. Author a scene JSON using `production/scene.template.json`; use `model_path` for downloaded GLB/GLTF/FBX/OBJ/STL models or a supported primitive.
4. Call `validate_video_scene_plan` before running Blender.
5. Run `blender -b --python blender_scripts/build_video_scene.py -- --spec scene.json --device CPU` or use `--device GPU` on a machine with a supported Cycles GPU.
6. Inspect the resulting MP4 and .blend, revise the shot, and render again.

## Rendering from GitHub Actions
The **Blender render test and on-demand video render** workflow runs a real headless Blender render on GitHub-hosted CPU runners when pushed or manually dispatched with `compute=cpu`. The output MP4 and .blend are uploaded as a short-lived Actions artifact.

For GPU rendering, manually dispatch with `compute=gpu`. This requires a repository-owned/self-hosted GitHub Actions runner registered with all labels `self-hosted, linux, blender, gpu`, Blender installed, and a working supported GPU driver. GitHub-hosted runners do not promise a GPU. This repo does not provision a GPU server or pay for cloud compute.

## Quality and limitations
- The builder creates mesh primitives and imports local GLB/GLTF/FBX/OBJ/STL models; it supports PBR basecolor/roughness/metallic/normal maps, HDRI world lighting, key light, camera transforms/keyframes, Eevee/Cycles and H.264 MP4.
- Cycles supports explicit CPU/GPU selection, sample count and denoising. GPU mode fails clearly if Blender detects no supported GPU; retry with CPU.
- It is a programmable Blender scene pipeline, not a text-to-video diffusion model and not a one-click clone of the output quality of a human-directed Opus workflow. Complex character rigging, lip-sync, facial acting, cloth/hair, mocap, advanced compositing, sound design and editorial still need dedicated assets/tools and iterative direction.
- GitHub Actions CPU rendering is suitable for smoke tests and small scenes, not guaranteed fast 4K/60 FPS production. GPU rendering needs your own GPU runner or a paid external compute provider.
- Keep Poly Haven attribution visible in the project/video description: **Powered by Poly Haven**.

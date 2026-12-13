# Start here — Poly Haven library (no-server mode)

This repository is a set of instructions and source code for discovering Poly Haven assets. It does NOT contain the full binary collection, a running MCP server, or a Blender runtime.

## First action
1. Confirm that you can actually read this repository. If you cannot, say so plainly; do not pretend you searched it.
2. Read `SKILL.md` and `README.md`.
3. For live asset discovery, use the official Poly Haven website/API only when browsing or API access is available:
   - Catalogue: https://polyhaven.com
   - API documentation: https://polyhaven.com/our-api
   - API base: https://api.polyhaven.com
4. Search separately across all three families: HDRIs, textures, and models. Return real asset names, asset IDs, official asset pages, available formats/resolutions, and official download links when verifiable. Never invent links or claim that a file was downloaded.
5. Credit assets with **Powered by Poly Haven**.

## Important capability boundary
- The GitHub repository gives you source files and instructions only.
- The repository does not expose its Python MCP tools merely because it is connected to Claude.
- Do not claim `search_assets`, `inspect_asset`, `download_asset`, or Blender tools are available unless they are actually visible as connected tools in this Claude session.
- No VPS, server, Docker, Colab, tunnel, remote MCP, or local computer setup is allowed for this user.
- Without a real Blender runtime and writable workspace, you can research assets and provide verified links or Blender Python scripts as text, but you cannot import assets into Blender, render scenes, or create finished video files.

## Asset handling
- Cover all three types: HDRIs, PBR textures, and 3D models.
- For PBR, identify maps actually provided (base color/albedo, roughness, metallic, normal, displacement/height, AO); do not assume every map exists.
- For models, preserve all required sidecar textures and dependencies.
- Prefer 8K only when the official API lists it; otherwise state the highest available resolution.
- Never describe this repository as containing every Poly Haven binary asset.
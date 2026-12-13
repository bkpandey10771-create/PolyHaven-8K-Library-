---
name: polyhaven-library
description: Discover and document Poly Haven HDRIs, PBR textures, and 3D models using the official public catalogue, with honest no-server capability limits.
---

# Poly Haven asset discovery — no-server mode

Always credit assets with **Powered by Poly Haven**.

## Required workflow
1. First verify repository access. If the user says Claude found nothing, check whether the repository is actually connected/readable before claiming any files were inspected.
2. Read `CLAUDE.md` and `README.md`.
3. Use the official catalogue/API when browsing/API access is available:
   - https://polyhaven.com
   - https://polyhaven.com/our-api
   - https://api.polyhaven.com
4. Search HDRIs, textures, and models as separate asset types. Return exact asset name, ID, official page, formats, resolutions, and official download URLs only when verified.
5. For textures, list only maps confirmed by the asset's file listing. For models, include required sidecar textures/dependencies.
6. Prefer 8K when available; otherwise report the highest actual available resolution.
7. Never claim downloads, imports, Blender operations, or renders succeeded unless the current session confirms them.

## Available repository code (not automatically callable tools)
The source package contains an API client, downloader, MCP server implementation, and Blender add-on. These are code files in GitHub, not live tools. Do not call or claim the following tools unless they are visibly connected in the current Claude session: `search_assets`, `inspect_asset`, `get_asset_taxonomy`, `get_category_counts`, `find_similar_assets`, `download_asset`, `bulk_download_assets`.

## No-server restriction
Do not ask the user to set up or use VPS, Railway, Docker, Colab, tunnels, remote MCP, or any always-on server. Do not ask for a PC or laptop.

Without an active Blender runtime and writable file workspace, you can provide research, verified official links, asset selection guidance, and Blender Python source text. You cannot download files into Blender, control Blender, or render finished videos through GitHub repository access alone.

## PBR and HDRI guidance
- Base Color/Albedo is sRGB.
- Roughness, Metallic, AO, Normal, and Height/Displacement are Non-Color data.
- Connect Normal maps through a Normal Map node.
- Connect HDRI Environment Texture to World Background.
- Do not invent missing maps or file variants.

## Bulk library truth
The repository contains downloader/catalogue code, not all Poly Haven binary files. A complete mirror requires substantial storage and bandwidth and is not part of this Git repository.
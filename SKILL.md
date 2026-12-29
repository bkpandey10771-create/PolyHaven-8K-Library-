---
name: polyhaven-library
description: Search the full public Poly Haven catalogue of HDRIs, PBR textures and 3D models from the repository's generated indexes, then inspect verified official file links.
---

# Poly Haven full-catalogue skill

Always credit live API use with **Powered by Poly Haven**.

## Mandatory full-catalogue workflow
1. Read repository `CLAUDE.md` and `catalog/README.md`.
2. Read the appropriate generated JSON index:
   - `catalog/assets.json` — all public assets
   - `catalog/hdris.json` — all HDRIs
   - `catalog/textures.json` — all PBR textures
   - `catalog/models.json` — all 3D models
3. When the user asks for all assets or broad discovery, search the complete relevant index, not a short hand-picked sample. Use exact JSON keys as asset IDs.
4. Use metadata to filter by name, description, category, tags, attributes and actual maximum resolution.
5. For every selected asset, retrieve its official file tree from `https://api.polyhaven.com/v2/files/{ASSET_ID}` using a descriptive User-Agent. Confirm every format, resolution, map, size, checksum, and dependency from that response.
6. Provide official page links `https://polyhaven.com/a/{ASSET_ID}` and direct download URLs only when returned by the official API.
7. If the catalogue index is missing, empty, or stale, check the GitHub Actions workflow **Refresh Poly Haven catalog**. State the observed status; never invent asset totals.

## Claude/GitHub access
When the GitHub connector is available, read the catalogue files directly from this repository. If Claude cannot read the repository, say so and do not pretend. Fall back to official web/API browsing only when available. Source code in the repo is not automatically callable as tools.

## Accuracy and capability
- These JSON files are metadata indexes, not binary copies of the HDRIs, PBR maps or model files. Binary files remain on Poly Haven and must be downloaded from verified official URLs.
- Report only PBR maps and model dependencies actually present in the file tree. Do not invent maps, resolutions, formats or links.
- An asset page is `https://polyhaven.com/a/{ASSET_ID}`.
- 8K is not guaranteed; report the highest resolution actually listed.
- A GitHub connection does not by itself provide a writable download workspace, live MCP tools, or Blender runtime.
- Never claim download/import/render success without confirmation from the current session.
- Public early-access metadata may be visible while file URLs require an eligible key; staging assets are not listed.
- For mobile-only users, explain which steps can be completed on a phone and which require a separate execution environment. Do not imply that attaching this repository alone creates live MCP tools or a Blender runtime.

## Material setup notes
- Base Color/Albedo uses sRGB.
- Roughness, Metallic, AO, Normal and Height/Displacement use Non-Color data.
- Connect Normal maps through a Normal Map node.
- Connect HDRI Environment Texture to World Background.

**Powered by Poly Haven.** Independent community project; not affiliated with Poly Haven.

# Complete Poly Haven catalogue indexes

These JSON files are generated from the official Poly Haven public API by GitHub Actions.

- [All assets](assets.json)
- [HDRIs](hdris.json)
- [PBR textures](textures.json)
- [3D models](models.json)

The workflow refreshes the files daily and after relevant source/workflow changes. It can also be started manually from GitHub Actions → Refresh Poly Haven catalog → Run workflow.

## How Claude should use this catalogue

1. Read the relevant JSON index from this folder (or query the official API for a fresher result).
2. Each object key is the exact Poly Haven asset ID. Its value contains the official metadata, including name, description, category, tags, attributes, available maximum resolution and preview URL when provided.
3. To inspect actual downloadable variants for a chosen asset, request `https://api.polyhaven.com/v2/files/{ASSET_ID}` with a descriptive User-Agent. That response contains the real file tree, URLs, sizes, hashes and dependency information for released assets.
4. Use the file tree to identify the actual PBR maps, HDRI formats/resolutions, model formats and required sidecar files. Never invent missing maps or variants.
5. Give the user the official Poly Haven asset page `https://polyhaven.com/a/{ASSET_ID}` and verified direct file URLs returned by the API. Credit the source as **Powered by Poly Haven** when using the live API.

## Important distinction

These are complete catalogue/metadata indexes, not copies of the binary asset files. The full binary library is large and remains hosted by Poly Haven. Claude can search the indexes and retrieve verified official download links; downloading/importing those binaries still requires an execution environment with writable storage and, for Blender operations, a Blender runtime. Reading this GitHub repository alone does not make Python/MCP tools or Blender runtime appear as live Claude tools.

The public API lists released assets and public early-access metadata. Early-access file downloads may require an eligible key; staging assets are not listed. See https://polyhaven.com/our-api.

**Powered by Poly Haven.** This is an independent community project and is not affiliated with Poly Haven.

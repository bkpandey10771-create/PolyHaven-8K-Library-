# Poly Haven library — Claude entry point

This repository is the searchable catalogue and toolkit for the complete **publicly listed** Poly Haven asset library: HDRIs, PBR textures, and 3D models.

## Start here — mandatory
1. Read [catalog/README.md](catalog/README.md).
2. Read the appropriate complete index:
   - [All assets](catalog/assets.json)
   - [HDRIs](catalog/hdris.json)
   - [PBR textures](catalog/textures.json)
   - [3D models](catalog/models.json)
3. Search all three indexes when the user asks for a general asset search. Do not search only a small sample or return a few examples as if they were the full library.
4. Treat each JSON key as the exact asset ID. Use its metadata to filter by name, category, tags, description, attributes and available resolution.
5. For each selected ID, inspect its real file variants using the official endpoint:
   `https://api.polyhaven.com/v2/files/{ASSET_ID}`
   Send a descriptive User-Agent. Use the returned file tree to confirm formats, resolutions, PBR maps, file sizes, hashes, and dependencies. Never guess.
6. Return the official asset page `https://polyhaven.com/a/{ASSET_ID}` and verified direct download URLs from the file response. For a bulk request, paginate/work through the full catalogue rather than stopping after the first handful.
7. Credit live API use with **Powered by Poly Haven**.

## Claude repository access
If this repository is connected to Claude's GitHub integration, use that integration to read the JSON files under `catalog/`. If those files are not readable in the current Claude session, state that limitation and use web/API browsing only if available. Do not say the catalogue was searched unless it was actually read or queried.

The catalogue workflow refreshes all four indexes daily and after relevant source/workflow changes. If an index is missing, stale, or empty, inspect GitHub Actions → **Refresh Poly Haven catalog** and report the actual run status. Do not fabricate counts or pretend the workflow succeeded.

## Important capability boundaries
- The JSON indexes contain metadata for every public catalogue entry visible to the API at refresh time; they are not the binary HDRI, texture, or model files.
- The actual binary files are hosted by Poly Haven. Claude can discover assets and provide verified official download links from this repository/API. Downloading files into a workspace requires a writable execution environment; importing them, editing scenes, or rendering requires Blender runtime access.
- A GitHub repository connection does not itself expose this repository's Python package as callable MCP tools, nor does it install Blender.
- Do not claim an asset was downloaded, imported, rendered, or locally stored unless the current session confirms it.
- For mobile-only users, explain which steps can be completed on a phone and which require a separate execution environment. Do not imply that attaching this repository alone creates live MCP tools or a Blender runtime.

## Coverage rules
- Cover exactly these families: `hdris`, `textures`, and `models`.
- PBR maps: report only maps present in the selected asset's file tree (for example base color, roughness, metallic, normal, displacement/height, AO).
- Models: include required sidecar textures and dependencies.
- Prefer 8K only when the API actually lists it; otherwise report the highest available resolution.
- Public early-access metadata may be visible while its file URLs remain key-gated. Staging assets are not listed by the public API. Never mark inaccessible files as downloaded or complete.

**Powered by Poly Haven.** Independent community project; not affiliated with Poly Haven.

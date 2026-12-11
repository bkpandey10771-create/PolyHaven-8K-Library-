---
name: polyhaven-library
description: Search, inspect, select, and download Poly Haven HDRIs, PBR textures, and 3D models. Use for realistic 3D assets, lighting environments, materials, models, or Poly Haven content.
---

# Poly Haven Library

Use this repository's official Poly Haven API integration. Always credit assets: **Powered by Poly Haven**.

## Workflow

1. Search the live catalog. Never invent asset IDs or claim a download exists without checking.
2. Filter by HDRIs, textures, or models as requested.
3. Inspect an asset's actual file tree before recommending a resolution or format.
4. Prefer 8K files. If 8K is unavailable, select the highest resolution actually exposed and clearly report it.
5. For models, 8K refers to texture-map resolution, not mesh geometry or polygon count.
6. Explain file sizes before large downloads. Never download the entire library unless the user explicitly asks and confirms storage and bandwidth implications.
7. Download only after the user requests it. Preserve folder structure and verify checksums when supplied.
8. For Blender tasks, distinguish HDRIs (environment lighting), textures (PBR maps), and models (mesh plus possible dependencies). Do not claim to import into Blender unless a Blender connection is actually available.
9. Use only official Poly Haven URLs returned by the API. Do not bypass access controls.
10. Follow the API's unique User-Agent and attribution conditions. Assets are CC0; use of the live API requires a visible Poly Haven credit.

## CLI

Commands available after installation:
- polyhaven list --type hdris
- polyhaven list --type textures
- polyhaven list --type models
- polyhaven list --search wood
- polyhaven info ASSET_ID
- polyhaven download ASSET_ID --output ./assets
- polyhaven catalog --output catalog/assets.json

## MCP tools

When the polyhaven-library MCP server is connected:
- search_assets(query, asset_type, limit)
- inspect_asset(asset_id)
- download_asset(asset_id, output_directory)

Search first, inspect second, download only on explicit user request. If MCP is not connected, do not claim it is; use CLI only in an executable environment.

## Resolution policy

The API file tree is the source of truth. Choose exact 8K if present; otherwise choose the highest labelled resolution. If no resolution is labelled, report that and list the available files. This project prefers 8K even if a larger variant exists.

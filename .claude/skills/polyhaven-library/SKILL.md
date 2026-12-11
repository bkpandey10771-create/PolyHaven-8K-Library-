---
name: polyhaven-library
description: Search, inspect, select, and download Poly Haven HDRIs, PBR textures, and 3D models, including all available resolutions and formats.
---

# Poly Haven Library

Use the official Poly Haven API integration. Always credit assets: **Powered by Poly Haven**.

## Workflow

1. Search the live catalog using `search_assets`; filter by `hdris`, `textures`, or `models`.
2. The catalog includes public early-access metadata. Staging assets are not exposed.
3. Inspect the exact asset with `inspect_asset` before choosing files.
4. Default mode prefers exact 8K, otherwise the highest labelled resolution.
5. Use `all_variants=true` when the user asks for all resolutions/formats; this can be a large download.
6. For models, inspect file formats and API-provided dependencies. Download dependencies when supplied.
7. Explain listed file sizes and storage needs before bulk downloads.
8. Never bulk-download the full library unless the user explicitly requests it. The MCP bulk tool requires `confirm_large_download=true` as a second safeguard.
9. Early-access file URLs require an eligible API key configured as `POLYHAVEN_API_KEY`; never ask the user to paste secrets into chat or commit keys.
10. Do not claim Blender import unless a Blender integration is actually connected.
11. Use only official API-returned URLs and follow attribution/User-Agent conditions.

## MCP tools

- `search_assets(query, asset_type, limit)`
- `inspect_asset(asset_id, all_variants)`
- `download_asset(asset_id, output_directory, all_variants)`
- `bulk_download_assets(asset_type, output_directory, all_variants, confirm_large_download, limit)`

## CLI

- `polyhaven list --type all`
- `polyhaven info ASSET_ID --all-variants`
- `polyhaven download ASSET_ID --all-variants`
- `polyhaven bulk-download --type all --dry-run`

## Important

The repository is an API client and downloader, not a copy of all Poly Haven binary files. Downloaded content is stored outside Git by default. Not every asset has 8K. Model 8K refers to texture maps, not geometry. Public early-access metadata does not mean the corresponding files are downloadable without an eligible key.

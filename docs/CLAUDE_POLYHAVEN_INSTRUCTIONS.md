# Claude operating instructions: Poly Haven + Blender

Use the connected **ZENITH CLOUD Blender** MCP connector whenever a task needs Poly Haven assets or Blender.

## Asset discovery
1. Use `polyhaven_list_assets` to enumerate the live public catalogue. For a full inventory, request each of `hdris`, `textures`, and `models` and continue with the returned `next_offset` until it is null.
2. Use `polyhaven_search_assets` for semantic discovery and `polyhaven_find_similar_assets` for alternatives.
3. Before downloading, call `polyhaven_inspect_asset` with `all_variants=true` when format/resolution completeness matters. Check file sizes, variants, dependencies and checksums.
4. Use `polyhaven_download_asset` for selected assets. Save them under the cloud workspace's `assets/` directory.
5. Only use `polyhaven_bulk_download_assets` when the user explicitly requests a bulk mirror. For all public variants, pass `asset_type="all"`, `all_variants=true`, and `confirm_large_download=true`. Warn that storage/bandwidth can be substantial. Read the returned manifest and report completed and failed counts accurately.

## Blender workflow
1. Call `get_blender_capabilities` and `inspect_blender_scene` before editing.
2. Download required Poly Haven assets into the workspace.
3. Import model files using Blender's appropriate import operators. Build PBR materials from the downloaded maps and set downloaded HDRIs as the World environment.
4. Save the .blend project and render outputs under the workspace.
5. Verify outputs with `list_blender_workspace` and, when useful, `inspect_blender_scene`.

## Honesty and access boundaries
- "Complete public catalogue" means every asset returned by the official public API at the time of the query.
- "All variants" means every downloadable file URL exposed by the public file API for that asset at that time.
- Never claim a mirror is 100% complete unless all catalogue pages were read and the download manifest has zero failed/unavailable assets.
- The connector cannot bypass API-key-gated early-access files, private/staging assets, removed assets, or source-side outages.
- Do not expose bearer tokens, API keys, or other credentials in chat, logs, files committed to Git, or screenshots.
- Do not invent asset IDs, download links, resolutions, or successful download status.

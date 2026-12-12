# Cloud Blender MCP

This runs a real Blender executable in a cloud VM/Colab session and exposes it as an authenticated remote MCP server. It does **not** install Blender on the user's phone, PC, or laptop.

## What Claude can control

The remote MCP tools expose the full Blender Python API and operator registry, rather than pretending a finite list can contain every Blender feature:
- `execute_blender_python`: full `bpy` API for modeling, sculpting, mesh editing, UVs, materials, shader nodes, geometry nodes, rigging, animation, constraints, drivers, particles, physics, cloth, hair/curves, simulations, cameras, lighting, compositing, rendering, import/export, and add-ons available in that Blender build.
- `run_blender_operator`: call Blender operators by identifier.
- `list_blender_operators`: discover installed operators.
- `inspect_blender_scene`, `get_blender_capabilities`, `save_blender_project`, `render_blender_scene`, `list_blender_workspace`.

Not every feature is enabled in every Blender build. Some add-ons/assets must be installed, and some workflows need compatible hardware or external dependencies.

## Security

The MCP endpoint is protected by a bearer token. Keep it private; it grants Python execution inside the cloud Blender workspace. Never commit the token, publish it in chat, or place it in the repository. Use a fresh random token for each runtime. Stop the tunnel and runtime when finished.

## Runtime

Use the notebook in `notebooks/colab_blender_remote_mcp.ipynb`. It installs Blender **inside the temporary cloud VM**, starts the MCP server and a Cloudflare quick tunnel, and prints:
- MCP URL ending in `/mcp`
- Bearer token for the Claude connector

The notebook is user-started and must remain running. Free Colab GPU access, quotas, and session duration are not guaranteed. If GPU is unavailable, use CPU or another cloud VM. The notebook mounts Google Drive and stores the Blender workspace under `MyDrive/ZENITH-Blender/workspace`, so projects, renders, and downloaded assets can survive a Colab runtime ending. This preserves files only; it does **not** keep Blender/MCP online, and the temporary tunnel URL/token must be recreated for each new session. Approve the Drive mount prompt in Colab and keep notebook output (especially the bearer token) private.

## Free Android setup

For the no-card Colab test path, follow [FREE_ANDROID_SETUP.md](FREE_ANDROID_SETUP.md). It opens the existing Android-friendly notebook, mounts Google Drive for persistent project files, and explains how to connect Claude. The compute session and tunnel remain temporary.

## Claude connection

For the complete persistent-host deployment, Claude connector setup, authentication header, first test, and troubleshooting steps, see [CLAUDE_CONNECT.md](CLAUDE_CONNECT.md).



In Claude's custom remote MCP connector, use the notebook's HTTPS MCP URL and add the HTTP header:
`Authorization: Bearer YOUR_RUNTIME_TOKEN`.

This is a remote server connection, not a repository upload. Uploading this repository to Claude alone cannot start or host Blender. The cloud runtime must be running and reachable.

The same remote endpoint exposes `polyhaven_list_assets` (paginated full public catalogue), `polyhaven_search_assets`, `polyhaven_inspect_asset`, `polyhaven_download_asset`, `polyhaven_bulk_download_assets`, taxonomy/category and similar-asset tools, plus `validate_video_scene_plan`. Claude can enumerate the live public catalogue, inspect every exposed file variant, download selected assets or bulk-download all public assets with `all_variants=true` and explicit large-download confirmation, then import them into Blender. Downloads are on-demand from the official API; the repository itself does not contain the complete Poly Haven binary library. Downloads are still on-demand from the official API; the repo does not contain the complete Poly Haven binary library.

The Colab runtime downloads the official Blender 5.2.5 LTS Linux binary into the temporary VM (not the user's device). The MCP endpoint also has `write_workspace_file` and `read_workspace_file_chunk` for transferring user assets and rendered outputs in bounded base64 chunks (4 MiB upload / 2 MiB download per call). Keep paths workspace-relative.

Add-on support includes `list_blender_addons` and `enable_blender_addon` for modules already installed in the cloud Blender build. The runtime does not magically include every third-party add-on; installing an add-on may require a compatible package, extension repository access, licensing, or extra dependencies.


## Permanent/stable endpoint option

For a stable HTTPS URL that does not change every Colab session, use the Docker + Caddy VPS deployment in [PERSISTENT_DEPLOYMENT.md](PERSISTENT_DEPLOYMENT.md). It adds automatic container restart, a health endpoint, HTTPS certificate management and persistent /data/workspace storage. The VPS provider still controls actual uptime; a free VM may stop or be reclaimed, so uninterrupted availability cannot be promised. Use a paid always-on VPS for the more reliable option. Do not use the Colab trycloudflare URL as a permanent endpoint.


## Claude tool coverage

After the remote MCP server is deployed and connected, Claude can use:
- `polyhaven_list_assets`: enumerate the full live public catalogue in pages (HDRIs, textures, models, or all).
- `polyhaven_search_assets` / `polyhaven_find_similar_assets`: discover assets.
- `polyhaven_inspect_asset`: inspect metadata, all exposed file formats/resolutions and dependencies.
- `polyhaven_download_asset`: download one asset into the persistent Blender workspace.
- `polyhaven_bulk_download_assets`: download a whole public category/catalogue; set `all_variants=true` and `confirm_large_download=true` to request every API-exposed variant. This can consume substantial storage and bandwidth.
- `polyhaven_asset_taxonomy` / `polyhaven_category_counts`: inspect categories and taxonomy.
- Blender tools: execute Blender Python, discover/run operators, inspect scenes, manage installed add-ons, save projects and render.

The word "all" means all public assets and file URLs returned to the connected runtime by Poly Haven's official API at that time. It cannot bypass API-key-gated early access, staging/private assets, removed files, unavailable downloads, or provider restrictions. A completed bulk run must be checked for failed items in its returned manifest; do not call it complete while failures remain.

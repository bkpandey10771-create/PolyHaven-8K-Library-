# Use this repository with Claude

## Claude Code with local MCP
Install in an environment where Claude Code can execute Python:

    python -m pip install -e ".[mcp]"

Configure the local stdio server (adjust the absolute working directory):

    {
      "mcpServers": {
        "polyhaven-library": {
          "command": "python",
          "args": ["-m", "polyhaven8k.mcp_server"],
          "cwd": "/absolute/path/to/PolyHaven-8K-Library-"
        }
      }
    }

Restart Claude Code. Tools: `search_assets`, `inspect_asset`, `get_asset_taxonomy`, `get_category_counts`, `find_similar_assets`, `download_asset`, and `bulk_download_assets`.

## Claude.ai web and mobile
A ZIP or GitHub repository attachment gives Claude source/instructions to read; it does not execute Python or create an MCP connection. Live tools inside Claude.ai require a deployed remote MCP server reachable over HTTPS and a connector that supports custom MCP servers. This repository currently ships a local stdio server, not a hosted endpoint.

## Coverage and download modes
- `/v2/assets`: live metadata catalog, including public early-access metadata.
- `/v2/search`: semantic search.
- `/v2/taxonomy/{type}`, `/v2/categories/{type}`: category taxonomy and counts.
- `/v2/info/{id}`, `/v2/files/{id}`, `/v2/similar/{id}`: asset metadata, file variants, and related assets.
- Early-access file lists require an eligible Poly Haven API key. Set `POLYHAVEN_API_KEY` in the server environment; never commit it.
- Default download: exact 8K where available, otherwise highest labelled resolution.
- `all_variants=true`: every file variant exposed by the API, including alternate resolutions/formats and unlabelled extras.
- Bulk download requires `confirm_large_download=true`; use a limit for testing.

## Blender
Install `blender_addon/polyhaven_workflow_tools.py` through Blender Preferences → Add-ons → Install from Disk. Enable “Poly Haven Workflow Tools”; open View3D → Sidebar → Poly Haven. This add-on processes local files: it can connect an HDRI to World, create a material from PBR texture maps, and import supported model formats. It is not a cloud Blender runtime.

## Android-only note
A phone can store/upload this repository, but it cannot make a local stdio MCP server reachable to Claude.ai by itself. Claude.ai live integration needs a hosted HTTPS MCP deployment or supported cloud development environment.

## Attribution
Show **Powered by Poly Haven** when presenting assets from the live API. Follow https://polyhaven.com/our-api.

## Claude remote Blender (no local Blender install)

For Claude.ai/mobile, launch the [Colab remote Blender MCP notebook](https://colab.research.google.com/github/bkpandey10771-create/PolyHaven-8K-Library-/blob/main/notebooks/colab_blender_remote_mcp.ipynb). It installs Blender inside a temporary cloud VM, starts the authenticated remote MCP server in `cloud/blender_mcp_server.py`, and creates a temporary HTTPS tunnel. In Claude's custom remote MCP connector, enter the notebook's URL ending in `/mcp` and add the header `Authorization: Bearer YOUR_RUNTIME_TOKEN`. Never publish or commit this token.

The remote server provides `execute_blender_python` (full `bpy` API), `run_blender_operator`, `list_blender_operators`, `inspect_blender_scene`, `get_blender_capabilities`, `render_blender_scene`, `save_blender_project`, and `list_blender_workspace`. This exposes the installed Blender build's operators and Python API rather than duplicating every UI button as a separate MCP tool. Add-ons and external dependencies must still be installed in that runtime when required.

The Colab session must remain running. Free GPU availability and session duration are not guaranteed. The workspace is temporary; export/download .blend files, renders and assets before stopping the session. A GitHub repository or ZIP by itself cannot start Blender or provide a live MCP endpoint.

The same remote endpoint also exposes the Poly Haven asset search, inspection, download, taxonomy and similar-asset tools (prefixed `polyhaven_`) plus `validate_video_scene_plan`. The Colab notebook installs this repository into the cloud runtime so Claude can download selected source assets and use them in Blender without a local installation.
The notebook now installs the official Blender 5.2.5 LTS binary inside Colab. For moving source assets into the cloud or retrieving renders/projects, Claude can use `write_workspace_file` (4 MiB chunks) and `read_workspace_file_chunk` (2 MiB chunks), using workspace-relative paths. Keep the runtime alive during transfers and export important work before it ends.
The cloud MCP also provides `list_blender_addons` and `enable_blender_addon` for add-ons bundled or preinstalled in that Blender build. It cannot guarantee every third-party add-on is present; install compatible packages and dependencies separately when needed.


## Persistent Claude ↔ Blender connection

For a stable endpoint independent of Colab, deploy the VPS service using [cloud/PERSISTENT_DEPLOYMENT.md](../cloud/PERSISTENT_DEPLOYMENT.md). Configure Claude once with https://YOUR_DOMAIN/mcp and the bearer token. Docker restart policies, health checks, Caddy HTTPS and persistent storage are included. A real always-on VPS and domain are required; the provider/network can still have outages, and no zero-disconnect guarantee is possible. The repository cannot provision or pay for that server automatically.

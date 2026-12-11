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

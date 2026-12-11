# Use this repository with Claude

## Claude Code with local MCP

Install the package in an environment where Claude Code can execute it:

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

Restart Claude Code. Tools: `search_assets`, `inspect_asset`, `download_asset`, `bulk_download_assets`.

## Claude.ai web and mobile

A ZIP or GitHub repository attachment gives Claude instructions/source code to read; it does not execute Python or create an MCP connection. Live tools inside Claude.ai require a deployed remote MCP server reachable over HTTPS and a Claude connector that supports custom MCP servers. This repository currently ships a local stdio MCP server, not a hosted endpoint.

## Coverage and download modes

- `/v2/assets` is used for the live metadata catalog and includes public early-access metadata.
- `/v2/files/{id}` supplies downloadable files for released assets.
- Early-access file lists require an eligible Poly Haven API key. Set `POLYHAVEN_API_KEY` in the server environment; never commit the key.
- Default download: exact 8K where available, otherwise highest labelled resolution.
- `all_variants=true`: every file variant exposed by the API, including alternate resolutions/formats and unlabelled extras.
- `bulk_download_assets`: guarded by `confirm_large_download=true`; it can consume substantial storage and bandwidth. Use a limit for testing.

## Android-only note

A phone can store/upload the repository, but it cannot make a local stdio MCP server reachable to Claude.ai by itself. Use a hosted HTTPS MCP deployment or a supported cloud development environment.

## Attribution

Show **Powered by Poly Haven** when presenting assets from the live API. Follow https://polyhaven.com/our-api.

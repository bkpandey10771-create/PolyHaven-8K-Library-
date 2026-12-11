# Use this repository with Claude

There are two distinct Claude workflows.

## Claude Code with local MCP

Clone this repository on a machine or cloud environment where Claude Code can access the folder.

    python -m pip install -e ".[mcp]"

Add this to the Claude Code MCP configuration, changing the working directory to the absolute repository path:

    {
      "mcpServers": {
        "polyhaven-library": {
          "command": "python",
          "args": ["-m", "polyhaven8k.mcp_server"],
          "cwd": "/absolute/path/to/PolyHaven-8K-Library-"
        }
      }
    }

Restart Claude Code and confirm these tools appear: search_assets, inspect_asset, download_asset.

The Claude Code skill is also included at .claude/skills/polyhaven-library/SKILL.md. Keep the root SKILL.md with it.

## Claude.ai web and mobile

Uploading or attaching this GitHub repository gives Claude instructions and source files to read. It does not run the Python program and does not automatically create an MCP connection.

For live search and downloads inside Claude.ai, a reachable remote MCP server must be deployed on a public HTTPS endpoint and connected in Claude's connector settings, if the user's Claude plan/workspace supports custom connectors. This repository currently provides a local stdio MCP server, not a hosted remote server. Do not enter the GitHub repository URL as if it were an MCP server URL.

## MCP tools

- search_assets: search the live official catalog by query and asset type.
- inspect_asset: inspect files, formats, sizes, hashes, and selected resolution.
- download_asset: download one selected asset to the server filesystem after user request.

## Android-only note

A phone can store and upload the repository, but running a persistent MCP server and giving Claude.ai access to local files is not automatic. A hosted HTTPS MCP deployment or supported cloud development environment is needed for a phone-only setup.

## Attribution

Show **Powered by Poly Haven** whenever presenting assets from the live API. Follow https://polyhaven.com/our-api.

# Poly Haven 8K Library

A lightweight command-line browser and downloader for **Poly Haven HDRIs, textures, and 3D models**. It reads the live official Poly Haven API and selects 8K files when available, otherwise the highest available resolution.

> **Powered by Poly Haven.** Assets hosted by Poly Haven are CC0. This independent community tool is not affiliated with or endorsed by Poly Haven.

## Features

- Lists HDRIs, textures, and models from the live catalog.
- Searches by asset ID or display name.
- Inspects available files, sizes, and the chosen resolution.
- Prefers an exact **8K** variant; if none exists, chooses the highest available resolution.
- Downloads all files exposed under the chosen resolution (including texture maps).
- Verifies MD5 checksums when supplied by the API.
- Keeps large downloads outside the Git repository by default.

**Important:** Not every asset has 8K files. For models, “8K” refers to texture-map resolution where available; it does not mean mesh polygon count. Some formats may expose dependencies differently. Assets without resolution-labelled folders are downloaded as returned and reported as unlabelled.

## Requirements

- Python 3.10+
- No third-party Python packages required

## Install

```bash
git clone https://github.com/bkpandey10771-create/PolyHaven-8K-Library-.git
cd PolyHaven-8K-Library-
python -m pip install -e .
```

On Android, install Termux, then install Python and Git inside Termux.

## Quick start

```bash
# List the live catalog
polyhaven list

# Filter by asset type
polyhaven list --type hdris
polyhaven list --type textures
polyhaven list --type models

# Search IDs and names
polyhaven list --search concrete

# Inspect available files and selected resolution
polyhaven info polyhaven_asset_id

# Download one asset (8K preferred, highest available fallback)
polyhaven download polyhaven_asset_id

# Choose a destination folder
polyhaven download polyhaven_asset_id --output ./my-downloads

# Export live metadata to JSON
polyhaven catalog --output catalog/assets.json
```

Replace `polyhaven_asset_id` with an ID shown by the list command. Downloads can be very large; download individual assets rather than attempting the entire library at once.

## Resolution selection

The downloader scans the official nested file listing for resolution folders such as `8k`, `16k`, or `4k`. It chooses `8k` when present; otherwise it chooses the highest resolution advertised for that asset. If no resolution folder is present, it downloads the available files returned by the API and reports that no resolution label was exposed.

## Official API and attribution

- API: https://api.polyhaven.com
- API documentation and terms: https://polyhaven.com/our-api
- Official API source: https://github.com/Poly-Haven/Public-API

The API requires a descriptive, unique `User-Agent`; this tool sends `PolyHaven8KLibrary/1.0 (GitHub: bkpandey10771-create/PolyHaven-8K-Library-)`. The live API requires a clear Poly Haven credit, provided above. The asset files are CC0; the API service has separate terms. Check the official terms before deploying a public service.

## Automation and tests

A daily GitHub Actions workflow refreshes `catalog/assets.json` with metadata only. It does **not** download or commit the large binary asset library.

Run tests locally:

```bash
python -m unittest discover -s tests -v
```


## Claude integration

This repository now includes a Claude skill and a Model Context Protocol (MCP) server.

- Root skill instructions: `SKILL.md`
- Claude Code skill: `.claude/skills/polyhaven-library/SKILL.md`
- MCP server: `polyhaven-library` with live search, asset inspection, and explicit-request downloads.
- Setup guide: [docs/CLAUDE_SETUP.md](docs/CLAUDE_SETUP.md)

For Claude Code, install the optional MCP dependency:

```bash
python -m pip install -e ".[mcp]"
python -m polyhaven8k.mcp_server
```

Then configure the local MCP server as described in the setup guide. **Uploading this repository to Claude.ai alone does not execute the code or connect MCP.** Claude.ai requires a reachable remote HTTPS MCP server for live tools; this repo currently contains a local stdio server, not a hosted service.

## License

The downloader code is MIT licensed (see [LICENSE](LICENSE)). Poly Haven asset files remain under Poly Haven's CC0 dedication; see the official site for details.

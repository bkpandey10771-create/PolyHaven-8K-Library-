# Poly Haven 8K Library

A live browser, catalog indexer, and downloader for **Poly Haven HDRIs, PBR textures, and 3D models**.

> **Powered by Poly Haven.** This independent tool is not affiliated with Poly Haven. Assets are CC0; the live API requires visible attribution and a unique User-Agent.

## What it covers

- Live catalog from the official **v2 API**: HDRIs, textures, and models, including public early-access metadata.
- Per-asset file inspection: formats, resolutions, sizes, checksums, and API-provided dependencies.
- Default download: exact 8K where available, otherwise highest labelled resolution.
- All-variants download: every resolution, format, and unlabelled extra exposed by the API.
- One-asset and resumable bulk-download workflows, with a manifest and completed-asset skipping.
- Claude MCP tools for search, inspect, one-asset download, and guarded bulk download.

**Important limits:** The Git repository/ZIP does not contain the complete original Poly Haven binary library. It connects to the official API and downloads files on demand. Staging assets are not exposed by the public API. Early-access metadata is public, but early-access file URLs require an eligible Poly Haven API key. Not every asset has 8K. For models, 8K means texture-map resolution, not mesh polygon count.

## Install

    git clone https://github.com/bkpandey10771-create/PolyHaven-8K-Library-.git
    cd PolyHaven-8K-Library-
    python -m pip install -e .

For MCP:

    python -m pip install -e ".[mcp]"

## CLI

    polyhaven list --type all
    polyhaven list --type hdris
    polyhaven list --type textures
    polyhaven list --type models
    polyhaven info ASSET_ID
    polyhaven info ASSET_ID --all-variants
    polyhaven download ASSET_ID
    polyhaven download ASSET_ID --all-variants
    polyhaven catalog --output catalog/assets.json

Bulk download is potentially very large:

    polyhaven bulk-download --type all --dry-run
    polyhaven bulk-download --type textures --limit 5
    polyhaven bulk-download --type all --all-variants

The bulk command writes `polyhaven-download-manifest.json`, resumes by skipping completed assets, and records failures. Start with `--dry-run` or a small `--limit`.

## Early access

Set `POLYHAVEN_API_KEY` in the environment of the CLI/MCP server only if you have an eligible key. Never put API keys in this repository or a ZIP.

## Claude

See [docs/CLAUDE_SETUP.md](docs/CLAUDE_SETUP.md). The repo includes `SKILL.md`, `CLAUDE.md`, and a local stdio MCP server. Uploading a ZIP to Claude.ai provides instructions and code to read; it does not execute the server. Claude.ai live MCP access requires a separately hosted HTTPS MCP endpoint and a supported custom connector.

## Tests

    python -m unittest discover -s tests -v

The daily GitHub Actions workflow refreshes metadata only. It does not commit asset binaries.

## Official API

- https://polyhaven.com/our-api
- https://github.com/Poly-Haven/Public-API

The API requires a descriptive unique User-Agent and clear Poly Haven credit. The asset files are CC0; API terms are separate.

## License

Downloader code: MIT. Poly Haven assets: CC0 under Poly Haven's dedication.

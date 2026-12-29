# Poly Haven 8K Library

[![Tests](https://github.com/bkpandey10771-create/PolyHaven-8K-Library-/actions/workflows/tests.yml/badge.svg)](https://github.com/bkpandey10771-create/PolyHaven-8K-Library-/actions/workflows/tests.yml)
[![Blender render workflow](https://github.com/bkpandey10771-create/PolyHaven-8K-Library-/actions/workflows/render.yml/badge.svg)](https://github.com/bkpandey10771-create/PolyHaven-8K-Library-/actions/workflows/render.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

An independent, open-source toolkit for discovering, inspecting, indexing, and downloading publicly listed **Poly Haven HDRIs, PBR textures, and 3D models**. It includes a Python CLI, an optional MCP server, Blender workflow tools, and generated catalogue indexes.

> **Powered by Poly Haven.** This project is independent and is not affiliated with or endorsed by Poly Haven. Poly Haven assets are published under CC0; this repository's original code is licensed under MIT. Live API use must follow the [Poly Haven API terms](https://polyhaven.com/our-api), including visible credit and a descriptive User-Agent.

## What it provides

- **Catalogue discovery:** generated JSON indexes for all, HDRI, texture, and model asset types.
- **Verified file inspection:** query the official API for available formats, resolutions, file sizes, checksums, and model dependencies.
- **8K-first selection:** choose 8K when the API lists it; otherwise use the highest available resolution.
- **CLI:** list, inspect, download, bulk-download with a resumable manifest, and regenerate catalogue indexes.
- **Claude/MCP integration:** optional MCP tools for searching, inspecting, and downloading assets.
- **Blender workflow tooling:** add-on and scripts for supported scene workflows.

## Catalogue indexes

The GitHub Actions workflow refreshes these generated indexes daily and after relevant source/workflow changes:

| Index | Contents |
|---|---|
| [All public assets](catalog/assets.json) | HDRIs, textures, and models |
| [HDRIs](catalog/hdris.json) | Publicly listed HDRI metadata |
| [PBR textures](catalog/textures.json) | Publicly listed texture metadata |
| [3D models](catalog/models.json) | Publicly listed model metadata |

See [catalog/README.md](catalog/README.md) for the index schema and freshness details. The index is a snapshot from the last successful refresh, not a live query.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m pip install .
polyhaven list --type all
polyhaven list --type textures --search stone
polyhaven info ASSET_ID
polyhaven download ASSET_ID

# Preview a bounded bulk download before fetching files
polyhaven bulk-download --type hdris --limit 3 --dry-run
# Download only after reviewing the preview; --confirm is required
polyhaven bulk-download --type hdris --limit 3 --confirm
```

Bulk downloads can consume substantial bandwidth and disk space. Start with
`--dry-run` and a small `--limit`. A real CLI bulk download is blocked unless
you explicitly add `--confirm` after reviewing the preview. The resumable
manifest is written to the selected output directory.

To install the optional MCP dependency:

```bash
python -m pip install ".[mcp]"
polyhaven-mcp
```

To generate an index locally:

```bash
polyhaven catalog --type all --output catalog/assets.json
```

Run `polyhaven --help` and `polyhaven <command> --help` for the complete command options.

## How asset selection works

1. Search the catalogue by asset ID, name, category, tags, or description.
2. Inspect the selected asset's official file tree at `https://api.polyhaven.com/v2/files/{ASSET_ID}`.
3. Choose only variants actually returned by the API. The selector prefers 8K when available and otherwise falls back to the highest available resolution.
4. Preserve required sidecar files and dependencies for models.
5. Use the official asset page: `https://polyhaven.com/a/{ASSET_ID}`.

Do not assume every asset has an 8K variant or every PBR map. Availability varies by asset and must be confirmed from its live file tree.

## Claude integration

Start with [CLAUDE.md](CLAUDE.md), [SKILL.md](SKILL.md), and [catalog/README.md](catalog/README.md). For step-by-step local Claude MCP setup, Claude.ai/mobile limitations, and the optional remote Blender workflow, see [docs/CLAUDE_SETUP.md](docs/CLAUDE_SETUP.md). For verified asset-selection guidance, see [docs/ASSET_WORKFLOW.md](docs/ASSET_WORKFLOW.md).

The MCP server source is `src/polyhaven8k/mcp_server.py`. Installing this repository does not automatically connect it to Claude. A local MCP-capable client must be configured to launch the server in an environment where the package and optional dependency are installed. Claude.ai/mobile needs a reachable remote MCP endpoint; attaching a ZIP or GitHub URL alone does not create live tools.

## Troubleshooting

- **The MCP server command is missing:** install the optional dependency with `python -m pip install ".[mcp]"`, then verify `polyhaven-mcp --help`.
- **An asset has no 8K option:** inspect its live file tree; the selector can only choose variants that the official API lists.
- **A download fails:** check network access, available disk space, API eligibility for that asset, and the official API response. Do not assume every catalogue entry has a public download URL.
- **A Blender workflow fails:** confirm that Blender is installed and that the script or add-on version matches the documented workflow. The Python package alone does not install Blender.

## Catalogue is not a binary mirror

The generated JSON files contain metadata, not copies of every HDRI, texture, or model. Binary assets remain hosted by Poly Haven. Downloading requires writable storage and network access; importing assets or rendering scenes requires a suitable Blender runtime.

A full binary mirror can require substantial storage and bandwidth. Review the official API's listed file sizes and available disk space before bulk downloading. Bulk operations should be intentional.

Public early-access metadata may be visible even when file URLs require an eligible API key. Staging assets are not included in the public catalogue. Never treat a metadata entry as proof that its files are publicly downloadable.

## Development and tests

```bash
python -m pip install ".[mcp]"
python -m compileall -q src tests blender_scripts cloud
python -m unittest discover -s tests -v
```

GitHub Actions runs the test suite and repository validation checks on pushes and pull requests. The catalogue refresh is a separate scheduled workflow.

## Contributing

Bug reports, reproducible examples, documentation improvements, and focused pull requests are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Security concerns should follow [SECURITY.md](SECURITY.md).

If you can test the CLI, MCP integration, or Blender workflows on a real setup, please join the [community testing issue](https://github.com/bkpandey10771-create/PolyHaven-8K-Library-/issues/4) and share your environment details and reproducible results.

## Project files

- `src/polyhaven8k/` — API client, selection logic, CLI, MCP server, and production helpers
- `catalog/` — generated public metadata indexes and usage notes
- `blender_addon/` and `blender_scripts/` — Blender integration
- `tests/` — automated unit tests
- `.github/workflows/` — CI validation and scheduled catalogue refresh

## License and attribution

- Original source code and documentation in this repository: [MIT License](LICENSE).
- Poly Haven assets: CC0 as published by Poly Haven; verify the official asset/API terms for current conditions.
- This project is not an official Poly Haven product.

**Powered by Poly Haven.**

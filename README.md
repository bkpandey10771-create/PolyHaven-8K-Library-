# Poly Haven 8K Library

A complete public-catalogue index and asset discovery toolkit for Poly Haven **HDRIs, PBR textures, and 3D models**.

> **Powered by Poly Haven.** Independent community project, not affiliated with Poly Haven. Poly Haven assets are CC0. Use of the live API requires visible credit and a unique descriptive User-Agent.

## Full catalogue indexes

GitHub Actions refreshes these indexes daily and after relevant source/workflow changes:

- [All public assets](catalog/assets.json)
- [All HDRIs](catalog/hdris.json)
- [All PBR textures](catalog/textures.json)
- [All 3D models](catalog/models.json)
- [How Claude should access the catalogue](catalog/README.md)

The indexes are generated from the official Poly Haven API and include each asset's metadata, tags, categories, attributes, and available resolution information. The generated files are intended to be read by Claude through the GitHub repository connection.

## How Claude uses an asset

1. Read the relevant complete JSON index in `catalog/`.
2. Search by exact asset ID, name, category, tags, description, and metadata.
3. Inspect the actual file variants using `https://api.polyhaven.com/v2/files/{ASSET_ID}`.
4. Use only verified official download URLs and include required dependencies.
5. Open the official asset page at `https://polyhaven.com/a/{ASSET_ID}`.

Claude instructions: [CLAUDE.md](CLAUDE.md) and [SKILL.md](SKILL.md).

## Important: catalogue vs. binary files

This repository is designed to index the entire public Poly Haven catalogue. It does **not** store copies of every binary asset. HDRIs, texture maps, and model files are hosted by Poly Haven; the API supplies verified file URLs, sizes, checksums, and dependencies. The complete binary collection is very large and is not suitable for committing into ordinary Git history.

Claude can search the full catalogue and identify/download-link assets. Actually downloading files requires a writable execution environment; importing them or rendering scenes requires Blender runtime access. Connecting GitHub alone does not create those capabilities.

The public API includes released assets and public early-access metadata. Some early-access file URLs require an eligible key; staging assets are not listed. See the [official API terms and documentation](https://polyhaven.com/our-api).

## Existing tools in this repository

- Official API client and catalogue downloader: `src/polyhaven8k/`
- Bulk mirror script with resumable manifest and MD5 verification: `scripts/mirror_all.py`
- Claude MCP server source: `src/polyhaven8k/mcp_server.py` (source code only; not automatically connected tools)
- Blender add-on: `blender_addon/polyhaven_workflow_tools.py`

Install and run the CLI in a Python environment:

```bash
python -m pip install .
polyhaven list --type all
polyhaven info ASSET_ID
polyhaven download ASSET_ID
polyhaven catalog --type all --output catalog/assets.json
```

A full binary mirror requires substantial storage and bandwidth. Do not run bulk downloads without first checking available storage and the official API's listed sizes.

**Powered by Poly Haven.**

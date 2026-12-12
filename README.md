# Poly Haven 8K Library

A live catalog browser, advanced API client, downloader, Claude MCP server, and Blender workflow add-on for Poly Haven HDRIs, PBR textures, and 3D models.

> **Powered by Poly Haven.** Independent community tool, not affiliated with Poly Haven. Poly Haven assets are CC0. The live API requires visible credit and a unique descriptive User-Agent.

## Features
- Official v2 API with legacy fallback; released assets and public early-access metadata.
- Semantic search, similar assets, per-type taxonomy/category metadata, asset details and file-tree inspection.
- Live browser UI at [web/index.html](web/index.html): type, text, category, tag and sort filters, previews and official asset links.
- 8K-first file selection; otherwise highest labelled resolution; optional all formats/resolutions.
- Download dependencies, MD5 verification, partial-download resume, bulk manifest and dry-run.
- Claude MCP tools for searching, inspecting, downloading and catalog discovery.
- Blender add-on: set local HDRI as World, create PBR materials and import local models.
- Claude-directed 3D video pipeline: validated scene plans, HDRI/PBR and model import, camera/pose animation, Rigify metarig support, shape-key lip sync from Rhubarb cue JSON, Eevee/Cycles rendering, and FFmpeg editing with subtitles, voice/music/SFX mix and H.264 export.

## Install
```bash
git clone https://github.com/bkpandey10771-create/PolyHaven-8K-Library-.git
cd PolyHaven-8K-Library-
python -m pip install -e .
python -m pip install -e ".[mcp]"
```

## CLI
```bash
polyhaven list --type all
polyhaven info ASSET_ID
polyhaven download ASSET_ID
polyhaven download ASSET_ID --all-variants
polyhaven bulk-download --type all --dry-run
polyhaven catalog --output catalog/assets.json
```
Start bulk downloads with dry-run or a small limit: the complete collection may require substantial storage and bandwidth.

## One-click Google Drive full mirror (Android friendly)

Open [the Google Colab full-mirror notebook](https://colab.research.google.com/github/bkpandey10771-create/PolyHaven-8K-Library-/blob/main/notebooks/colab_full_polyhaven_mirror.ipynb), mount Google Drive, then run the cells in order. It downloads all public HDRI, texture, and model file variants (including API-provided dependencies) into `MyDrive/PolyHaven-Full-Mirror`, verifies MD5 hashes, and saves a resumable manifest. The full run may exceed available Drive storage or take a long time. The user must start the Colab session and authorize Drive; this repository cannot access a user's Drive or run their Colab session on their behalf.

## Complete public-library mirror

To mirror **every publicly downloadable file variant** for all three asset families (HDRIs, PBR textures, and 3D models), including every format/resolution and nested dependencies, run:

```bash
python -m pip install -e .
python scripts/mirror_all.py --output /path/to/storage/PolyHaven-Full-Mirror
```

The script writes per-type metadata catalogs and taxonomy snapshots, downloads all file URLs exposed by the official API, verifies MD5 hashes, retries failures, and records progress in `mirror-manifest.json` so it can be rerun. Use `--limit 2` first to test, then omit the limit for the full mirror. Expect very large storage and bandwidth requirements.

**Important:** GitHub is the code/catalog home, not the binary asset host. This repository intentionally does not commit the full multi-terabyte-scale binary library. The mirror is created on the storage location you choose. The public API cannot provide staging assets or key-gated early-access files without the required access; those are reported as unavailable rather than falsely marked complete. A successful run covers every downloadable URL exposed to the API account at the time of the run.

## Browser UI

Run `polyhaven-browser` in an environment with Python, then open `http://127.0.0.1:8765`. The local server proxies API requests with the required descriptive User-Agent; do not open the HTML file directly as a file:// URL.

## Blender
Install `blender_addon/polyhaven_workflow_tools.py` from Blender Preferences → Add-ons → Install from Disk. Enable “Poly Haven Workflow Tools”; open View3D → Sidebar → Poly Haven. The add-on works on files already downloaded locally; it does not run Blender in the cloud or fetch assets itself.

## Claude MCP
See [docs/CLAUDE_SETUP.md](docs/CLAUDE_SETUP.md). This repository supplies a local stdio MCP server. Claude.ai/mobile custom connectors require a separately deployed remote HTTPS MCP endpoint; this repo is not hosted as a remote service yet.

## Video production notes

See [docs/AI_VIDEO_WORKFLOW.md](docs/AI_VIDEO_WORKFLOW.md), [character template](production/character.template.json), and [edit template](production/edit.template.json). Rigify requires a fitted metarig; lip sync requires facial shape keys and external Rhubarb timing output. GitHub Actions tests CPU rendering. GPU rendering can be attempted with the [Colab GPU notebook](notebooks/colab_blender_gpu.ipynb) if Colab grants a GPU session, or with your own self-hosted runner; availability is not guaranteed.

- This repository does not contain all Poly Haven binary files. It queries the official API and downloads selected files on demand.
- Not every asset has an 8K version. For models, 8K describes texture maps, not mesh polygon count.
- Public early-access metadata is visible; early-access file URLs require an eligible API key. Staging assets are not listed by the public API.
- API usage and CC0 asset licensing are separate. Do not commit API keys or downloaded asset binaries.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Full cloud Blender control (no local install)

For Claude to operate Blender without installing Blender on your phone, PC, or laptop, use the authenticated remote MCP runtime in [cloud/README.md](cloud/README.md) and launch [the Colab remote MCP notebook](https://colab.research.google.com/github/bkpandey10771-create/PolyHaven-8K-Library-/blob/main/notebooks/colab_blender_remote_mcp.ipynb). Blender is installed only inside the temporary cloud VM. Claude receives the full Blender Python API through authenticated MCP tools, including generic Python execution and operator discovery. Keep the Colab session running and configure Claude's remote MCP connector with the printed HTTPS URL and bearer header. Free GPU/session availability is not guaranteed; export files before the runtime ends. Uploading this repo alone does not host Blender.
The remote notebook installs the official Blender 5.2.5 LTS binary in the cloud VM and includes chunked workspace upload/download MCP tools for moving assets and render outputs without local Blender installation.


## Persistent Blender server (stable Claude MCP URL)

For a server that stays available independently of a Colab notebook, deploy the Docker-based VPS service described in [cloud/PERSISTENT_DEPLOYMENT.md](cloud/PERSISTENT_DEPLOYMENT.md). It uses Blender 5.2.5 LTS, a stable HTTPS domain, Docker restart policies, health checks and persistent project storage. A VPS and domain are required; a paid always-on VPS is the dependable option. This does not guarantee zero downtime or provide a free GPU. The Colab notebook remains a temporary/testing option, not the permanent endpoint.

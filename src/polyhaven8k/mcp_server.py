"""Model Context Protocol server exposing Poly Haven to Claude and other MCP clients."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from .api import get_assets, get_files
from .cli import safe_name, download_one, human_size
from .selection import select_files

mcp = FastMCP("polyhaven-library")


@mcp.tool()
def search_assets(query: str = "", asset_type: str = "all", limit: int = 30) -> list[dict[str, Any]]:
    """Search the live Poly Haven catalog. Type: all, hdris, textures, or models."""
    if asset_type not in {"all", "hdris", "textures", "models"}:
        raise ValueError("asset_type must be all, hdris, textures, or models")
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    assets = get_assets(asset_type)
    needle = query.strip().lower()
    results = []
    for asset_id, item in assets.items():
        tags = item.get("tags", [])
        searchable = f"{asset_id} {item.get('name', '')} {item.get('description', '')} {' '.join(tags if isinstance(tags, list) else [])}"
        if needle and needle not in searchable.lower():
            continue
        results.append({
            "id": asset_id,
            "name": item.get("name", asset_id),
            "description": item.get("description", ""),
            "category": item.get("category", ""),
            "tags": tags,
            "type": item.get("type"),
        })
        if len(results) >= limit:
            break
    return results


@mcp.tool()
def inspect_asset(asset_id: str) -> dict[str, Any]:
    """Inspect formats, resolutions, sizes, and 8K-first file selection for one asset."""
    tree = get_files(asset_id)
    selected, resolution = select_files(tree)
    return {
        "asset_id": asset_id,
        "selected_resolution": resolution,
        "selected_file_count": len(selected),
        "selected_files": [
            {
                "path": "/".join(str(p) for p in item.get("_path", [])),
                "url": item.get("url"),
                "size_bytes": item.get("size"),
                "size_human": human_size(item.get("size")),
                "md5": item.get("md5"),
                "includes": item.get("includes", {}),
            }
            for item in selected
        ],
        "note": "8K is preferred when present; otherwise highest labelled resolution is selected. For models, resolution means texture-map resolution, not mesh polygon count.",
    }


@mcp.tool()
def download_asset(asset_id: str, output_directory: str = "PolyHaven-Downloads") -> dict[str, Any]:
    """Download one asset's selected 8K-first files. Use only after explicit user request."""
    tree = get_files(asset_id)
    selected, resolution = select_files(tree)
    if not selected:
        return {"asset_id": asset_id, "downloaded": 0, "message": "No downloadable files were exposed by the API."}
    root = Path(output_directory).expanduser() / safe_name(asset_id)
    completed = []
    for item in selected:
        parts = [safe_name(str(part)) for part in item.get("_path", ())]
        filename = parts[-1] if parts else "download"
        destination = root.joinpath(*parts[:-1], filename)
        download_one(item, destination)
        completed.append(str(destination))
        includes = item.get("includes", {})
        if isinstance(includes, dict):
            for include_name, include_info in includes.items():
                if not isinstance(include_info, dict) or not include_info.get("url"):
                    continue
                include_path = destination.parent / safe_name(str(include_name))
                download_one(include_info, include_path)
                completed.append(str(include_path))
    return {
        "asset_id": asset_id,
        "selected_resolution": resolution,
        "downloaded": len(completed),
        "files": completed,
        "destination": str(root.resolve()),
        "credit": "Powered by Poly Haven — https://polyhaven.com",
    }


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

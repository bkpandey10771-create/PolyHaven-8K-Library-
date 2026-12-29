"""Claude MCP tools for the Poly Haven live asset library."""
from __future__ import annotations
from typing import Any
from mcp.server.fastmcp import FastMCP
from .api import get_assets, get_files, get_asset_info, search_assets as api_search, get_taxonomy, get_categories, get_similar
from .selection import select_files
from .cli import download_asset as download_asset_cli, human_size, safe_name
from .production import validate_scene_spec

mcp = FastMCP("Poly Haven 8K Library")

def _search_assets_impl(query: str = "", asset_type: str = "all", limit: int = 50,
                        category: str = "", tag: str = "", sort: str = "relevance") -> list[dict[str, Any]]:
    """Search and filter catalogue entries while preserving semantic relevance order."""
    if asset_type not in {"all", "hdris", "textures", "models"}:
        raise ValueError("asset_type must be all, hdris, textures, or models")
    if not 1 <= limit <= 100:
        raise ValueError("limit must be 1..100")
    if sort not in {"relevance", "popular", "name", "newest"}:
        raise ValueError("sort must be relevance, popular, name, or newest")

    catalogue = get_assets(asset_type)
    if query.strip():
        ranked = api_search(query, asset_type, limit)
        ids = ranked.get("results", []) if isinstance(ranked, dict) else ranked
        if isinstance(ids, dict):
            ids = ids.get("results", [])
        if not isinstance(ids, list):
            raise ValueError("Unexpected semantic search response: expected a results list.")
        ordered = []
        for result in ids:
            asset_id = result if isinstance(result, str) else (
                result.get("slug") or result.get("id") or result.get("asset_id")
                if isinstance(result, dict) else None
            )
            if asset_id and asset_id in catalogue:
                ordered.append((asset_id, catalogue[asset_id]))
    else:
        ordered = list(catalogue.items())

    cat = category.casefold().strip()
    tagq = tag.casefold().strip()
    results = []
    for asset_id, item in ordered:
        if not isinstance(item, dict):
            continue
        tags = item.get("tags", [])
        tag_values = tags if isinstance(tags, list) else []
        if cat and cat not in str(item.get("category", "")).casefold():
            continue
        if tagq and not any(tagq in str(value).casefold() for value in tag_values):
            continue
        results.append({
            "id": asset_id,
            "name": item.get("name", asset_id),
            "type": item.get("type"),
            "category": item.get("category"),
            "tags": tags,
            "description": item.get("description"),
            "thumbnail_url": item.get("thumbnail_url"),
            "download_count": item.get("download_count"),
        })

    if sort == "popular":
        results.sort(key=lambda item: item.get("download_count") or 0, reverse=True)
    elif sort == "name":
        results.sort(key=lambda item: str(item["name"]).casefold())
    elif sort == "newest":
        results.sort(key=lambda item: item.get("date_published") or 0, reverse=True)
    return results[:limit]


@mcp.tool()
def search_assets(query: str = "", asset_type: str = "all", limit: int = 50,
                  category: str = "", tag: str = "", sort: str = "relevance") -> list[dict[str, Any]]:
    """Search Poly Haven semantically; optionally filter by category/tag and sort."""
    return _search_assets_impl(query, asset_type, limit, category, tag, sort)

@mcp.tool()
def inspect_asset(asset_id: str, all_variants: bool = False) -> dict[str, Any]:
    """Return full metadata, file variants, checksums, sizes, and dependencies."""
    info=get_asset_info(asset_id); tree=get_files(asset_id)
    selected,resolution=select_files(tree,all_variants=all_variants)
    return {"asset_id":asset_id,"metadata":info,"selection":resolution,"file_count":len(selected),
            "files":[{"path":"/".join(str(p) for p in x.get("_path",[])),"url":x.get("url"),
                      "size_bytes":x.get("size"),"size_human":human_size(x.get("size")),"md5":x.get("md5"),
                      "includes":x.get("includes",{})} for x in selected]}

@mcp.tool()
def get_asset_taxonomy(asset_type: str) -> dict[str, Any]:
    """Get full category taxonomy and attribute schema for HDRIs, textures, or models."""
    return get_taxonomy(asset_type)

@mcp.tool()
def get_category_counts(asset_type: str = "all") -> dict[str, Any]:
    """Get category counts from the current Poly Haven catalog."""
    return get_categories(asset_type)

@mcp.tool()
def find_similar_assets(asset_id: str, limit: int = 20) -> Any:
    """Find assets similar to a selected Poly Haven asset."""
    return get_similar(asset_id, limit)

@mcp.tool()
def download_asset(asset_id: str, output_directory: str = "PolyHaven-Downloads",
                   all_variants: bool = False) -> dict[str, Any]:
    """Download one asset and any API-provided dependencies."""
    tree=get_files(asset_id); selected,resolution=select_files(tree,all_variants=all_variants)
    if not selected: return {"asset_id":asset_id,"downloaded":0,"message":"No downloadable files exposed."}
    from pathlib import Path
    root=Path(output_directory).expanduser()/safe_name(asset_id); completed=[]
    for item in selected:
        parts=[safe_name(str(p)) for p in item.get("_path",())]
        target=root.joinpath(*(parts[:-1] if parts else []),parts[-1] if parts else "download")
        download_asset_cli  # keep CLI implementation available for compatibility
        from .cli import download_one
        download_one(item,target); completed.append(str(target))
        for name,dep in (item.get("includes") or {}).items():
            if isinstance(dep,dict) and isinstance(dep.get("url"),str):
                dep_target=target.parent/safe_name(str(name)); download_one(dep,dep_target); completed.append(str(dep_target))
    return {"asset_id":asset_id,"selection":resolution,"downloaded":len(completed),
            "files":completed,"destination":str(root.resolve()),"credit":"Powered by Poly Haven — https://polyhaven.com"}

@mcp.tool()
def bulk_download_assets(asset_type: str = "all", output_directory: str = "PolyHaven-Downloads",
                         all_variants: bool = False, confirm_large_download: bool = False,
                         limit: int = 0) -> dict[str, Any]:
    """Bulk download the catalog. Requires explicit confirmation; this can use substantial storage."""
    if asset_type not in {"all","hdris","textures","models"}: raise ValueError("Invalid asset_type")
    ids=sorted(get_assets(asset_type))
    if limit>0: ids=ids[:limit]
    if not confirm_large_download:
        return {"confirmation_required":True,"asset_count":len(ids),"asset_type":asset_type,
                "message":"No files downloaded. Confirm a large download before calling again."}
    from pathlib import Path
    import json
    root=Path(output_directory).expanduser(); root.mkdir(parents=True,exist_ok=True)
    manifest_path=root/"polyhaven-download-manifest.json"
    manifest=json.loads(manifest_path.read_text("utf-8")) if manifest_path.exists() else {"completed":{},"failed":{}}
    for asset_id in ids:
        if asset_id in manifest["completed"]: continue
        try:
            count,size=download_asset_cli(asset_id,str(root),all_variants)
            manifest["completed"][asset_id]={"files":count,"listed_bytes":size}; manifest["failed"].pop(asset_id,None)
        except Exception as exc: manifest["failed"][asset_id]=str(exc)
        manifest_path.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    return {"assets_queued":len(ids),"completed":len(manifest["completed"]),
            "failed":len(manifest["failed"]),"manifest":str(manifest_path),"destination":str(root.resolve())}

@mcp.tool()
def validate_video_scene_plan(scene_spec: dict[str, Any]) -> dict[str, Any]:
    """Validate a Claude-authored Blender 3D animation scene plan before rendering."""
    return validate_scene_spec(scene_spec)

def main() -> None: mcp.run()
if __name__ == "__main__": main()mcp = FastMCP("Poly Haven 8K Library")

def _search_assets_impl(query: str = "", asset_type: str = "all", limit: int = 50,
                        category: str = "", tag: str = "", sort: str = "relevance") -> list[dict[str, Any]]:
    """Search and filter catalogue entries while preserving semantic relevance order."""
    if asset_type not in {"all", "hdris", "textures", "models"}:
        raise ValueError("asset_type must be all, hdris, textures, or models")
    if not 1 <= limit <= 100:
        raise ValueError("limit must be 1..100")
    if sort not in {"relevance", "popular", "name", "newest"}:
        raise ValueError("sort must be relevance, popular, name, or newest")

    catalogue = get_assets(asset_type)
    if query.strip():
        ranked = api_search(query, asset_type, limit)
        ids = ranked.get("results", []) if isinstance(ranked, dict) else ranked
        if isinstance(ids, dict):
            ids = ids.get("results", [])
        if not isinstance(ids, list):
            raise ValueError("Unexpected semantic search response: expected a results list.")
        ordered = []
        for result in ids:
            asset_id = result if isinstance(result, str) else (
                result.get("slug") or result.get("id") or result.get("asset_id")
                if isinstance(result, dict) else None
            )
            if asset_id and asset_id in catalogue:
                ordered.append((asset_id, catalogue[asset_id]))
    else:
        ordered = list(catalogue.items())

    cat = category.casefold().strip()
    tagq = tag.casefold().strip()
    results = []
    for asset_id, item in ordered:
        if not isinstance(item, dict):
            continue
        tags = item.get("tags", [])
        tag_values = tags if isinstance(tags, list) else []
        if cat and cat not in str(item.get("category", "")).casefold():
            continue
        if tagq and not any(tagq in str(value).casefold() for value in tag_values):
            continue
        results.append({
            "id": asset_id,
            "name": item.get("name", asset_id),
            "type": item.get("type"),
            "category": item.get("category"),
            "tags": tags,
            "description": item.get("description"),
            "thumbnail_url": item.get("thumbnail_url"),
            "download_count": item.get("download_count"),
        })

    if sort == "popular":
        results.sort(key=lambda item: item.get("download_count") or 0, reverse=True)
    elif sort == "name":
        results.sort(key=lambda item: str(item["name"]).casefold())
    elif sort == "newest":
        results.sort(key=lambda item: item.get("date_published") or 0, reverse=True)
    return results[:limit]


@mcp.tool()
def search_assets(query: str = "", asset_type: str = "all", limit: int = 50,
                  category: str = "", tag: str = "", sort: str = "relevance") -> list[dict[str, Any]]:
    """Search Poly Haven semantically; optionally filter by category/tag and sort."""
    return _search_assets_impl(query, asset_type, limit, category, tag, sort)


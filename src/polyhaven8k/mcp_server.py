"""MCP server exposing the complete public Poly Haven catalog and downloads."""
from __future__ import annotations
from pathlib import Path
from typing import Any
from mcp.server.fastmcp import FastMCP
from .api import get_assets, get_files
from .cli import safe_name, download_one, human_size, download_asset as download_asset_cli
from .selection import select_files

mcp = FastMCP("polyhaven-library")

@mcp.tool()
def search_assets(query: str = "", asset_type: str = "all", limit: int = 30) -> list[dict[str, Any]]:
    """Search live Poly Haven v2 metadata, including public early-access metadata."""
    if asset_type not in {"all", "hdris", "textures", "models"}: raise ValueError("Invalid asset_type")
    if not 1 <= limit <= 100: raise ValueError("limit must be between 1 and 100")
    assets = get_assets(asset_type); needle = query.strip().lower(); results = []
    for asset_id, item in assets.items():
        tags = item.get("tags", [])
        searchable = f"{asset_id} {item.get('name','')} {item.get('description','')} {' '.join(tags if isinstance(tags,list) else [])}"
        if needle and needle not in searchable.lower(): continue
        results.append({"id":asset_id,"name":item.get("name",asset_id),"description":item.get("description",""),
                        "category":item.get("category",""),"tags":tags,"type":item.get("type"),
                        "date_published":item.get("date_published"),"download_count":item.get("download_count")})
        if len(results) >= limit: break
    return results

@mcp.tool()
def inspect_asset(asset_id: str, all_variants: bool = False) -> dict[str, Any]:
    """Inspect available formats, resolutions, sizes, checksums and dependencies."""
    tree=get_files(asset_id); selected,resolution=select_files(tree,all_variants=all_variants)
    return {"asset_id":asset_id,"selection":resolution,"file_count":len(selected),
            "files":[{"path":"/".join(str(p) for p in x.get("_path",[])),"url":x.get("url"),
                      "size_bytes":x.get("size"),"size_human":human_size(x.get("size")),"md5":x.get("md5"),
                      "includes":x.get("includes",{})} for x in selected],
            "note":"8K preferred by default, otherwise highest labelled resolution. all_variants=true returns all exposed variants. Early-access file URLs require a Poly Haven early-access API key (POLYHAVEN_API_KEY)."}

@mcp.tool()
def download_asset(asset_id: str, output_directory: str = "PolyHaven-Downloads", all_variants: bool = False) -> dict[str, Any]:
    """Download one asset after explicit user request; optionally download every format/resolution."""
    tree=get_files(asset_id); selected,resolution=select_files(tree,all_variants=all_variants)
    if not selected: return {"asset_id":asset_id,"downloaded":0,"message":"No downloadable files exposed."}
    root=Path(output_directory).expanduser()/safe_name(asset_id); completed=[]
    for item in selected:
        parts=[safe_name(str(p)) for p in item.get("_path",())]
        target=root.joinpath(*(parts[:-1] if parts else []),parts[-1] if parts else "download")
        download_one(item,target); completed.append(str(target))
        includes=item.get("includes",{})
        if isinstance(includes,dict):
            for name,dep in includes.items():
                if isinstance(dep,dict) and isinstance(dep.get("url"),str):
                    dep_target=target.parent/safe_name(str(name)); download_one(dep,dep_target); completed.append(str(dep_target))
    return {"asset_id":asset_id,"selection":resolution,"downloaded":len(completed),"files":completed,
            "destination":str(root.resolve()),"credit":"Powered by Poly Haven — https://polyhaven.com"}

@mcp.tool()
def bulk_download_assets(asset_type: str = "all", output_directory: str = "PolyHaven-Downloads",
                         all_variants: bool = False, confirm_large_download: bool = False,
                         limit: int = 0) -> dict[str, Any]:
    """Bulk download the selected released catalog. Requires confirm_large_download=true; this can consume substantial storage/bandwidth."""
    if asset_type not in {"all","hdris","textures","models"}: raise ValueError("Invalid asset_type")
    assets=get_assets(asset_type); ids=sorted(assets)
    if limit > 0: ids=ids[:limit]
    if not confirm_large_download:
        return {"confirmation_required":True,"asset_count":len(ids),"asset_type":asset_type,
                "message":"No files downloaded. Call again with confirm_large_download=true only after the user explicitly approves the large download."}
    root=Path(output_directory).expanduser(); root.mkdir(parents=True,exist_ok=True)
    manifest_path=root/"polyhaven-download-manifest.json"
    import json
    manifest=json.loads(manifest_path.read_text("utf-8")) if manifest_path.exists() else {"completed":{},"failed":{}}
    for asset_id in ids:
        if asset_id in manifest["completed"]: continue
        try:
            count,size=download_asset_cli(asset_id,str(root),all_variants)
            manifest["completed"][asset_id]={"files":count,"listed_bytes":size}
            manifest["failed"].pop(asset_id,None)
        except Exception as exc: manifest["failed"][asset_id]=str(exc)
        manifest_path.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    return {"assets_queued":len(ids),"completed":len(manifest["completed"]),"failed":len(manifest["failed"]),
            "manifest":str(manifest_path),"destination":str(root.resolve())}

def main() -> None: mcp.run()
if __name__ == "__main__": main()

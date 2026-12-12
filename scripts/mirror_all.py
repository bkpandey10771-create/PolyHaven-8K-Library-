#!/usr/bin/env python3
"""Mirror every publicly downloadable Poly Haven file variant.

Downloads all formats/resolutions exposed by the official file API, including
nested dependencies. Binary assets are stored outside Git; metadata and a
verified per-file manifest are written alongside the mirror.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from polyhaven8k.api import APIError, USER_AGENT, get_assets, get_files, get_taxonomy
from polyhaven8k.selection import collect_files

TYPES = ("hdris", "textures", "models")


def safe(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._") or "asset"


def digest(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download(item: dict[str, Any], destination: Path, retries: int = 3) -> str:
    destination.parent.mkdir(parents=True, exist_ok=True)
    expected = str(item.get("md5") or "").lower()
    if destination.is_file() and (not expected or digest(destination) == expected):
        return "already-valid"
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            request = urllib.request.Request(item["url"], headers={"User-Agent": USER_AGENT})
            temporary = destination.with_name(destination.name + ".part")
            with urllib.request.urlopen(request, timeout=180) as response, temporary.open("wb") as out:
                while chunk := response.read(1024 * 1024):
                    out.write(chunk)
            actual = digest(temporary)
            if expected and actual != expected:
                temporary.unlink(missing_ok=True)
                raise RuntimeError(f"MD5 mismatch (expected {expected}, got {actual})")
            temporary.replace(destination)
            return "downloaded"
        except Exception as exc:
            last_error = exc
            time.sleep(2 ** attempt)
    raise RuntimeError(f"{item.get('url')}: {last_error}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="PolyHaven-Full-Mirror", help="Destination folder")
    parser.add_argument("--types", nargs="+", choices=TYPES, default=list(TYPES))
    parser.add_argument("--limit", type=int, default=0, help="Optional test limit per asset type")
    args = parser.parse_args()
    root = Path(args.output).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    state_path = root / "mirror-manifest.json"
    state = json.loads(state_path.read_text("utf-8")) if state_path.exists() else {
        "source": "https://polyhaven.com",
        "asset_types": {},
        "files": {},
        "unavailable": {},
    }

    catalogs: dict[str, Any] = {}
    taxonomies: dict[str, Any] = {}
    for asset_type in args.types:
        print(f"Fetching {asset_type} catalogue…", flush=True)
        assets = get_assets(asset_type)
        catalogs[asset_type] = assets
        try:
            taxonomies[asset_type] = get_taxonomy(asset_type)
        except Exception as exc:
            taxonomies[asset_type] = {"error": str(exc)}
        ids = sorted(assets)
        if args.limit:
            ids = ids[:args.limit]
        state["asset_types"][asset_type] = {
            "catalog_count": len(assets),
            "processed_count": len(ids),
        }
        for index, asset_id in enumerate(ids, 1):
            print(f"[{asset_type} {index}/{len(ids)}] {asset_id}", flush=True)
            try:
                tree = get_files(asset_id)
                items = collect_files(tree)
                if not items:
                    state["unavailable"].pop(asset_id, None)
                    state["unavailable"][asset_id] = "No public downloadable file URLs returned"
                    continue
                # Include every primary file plus every API-provided dependency
                # (for example model texture/sidecar files) in the mirror queue.
                queue: list[dict[str, Any]] = []
                for item in items:
                    queue.append(item)
                    includes = item.get("includes") or {}
                    if isinstance(includes, dict):
                        parent_path = tuple(str(p) for p in item.get("_path", ()))
                        for dependency_name, dependency in includes.items():
                            if isinstance(dependency, dict) and isinstance(dependency.get("url"), str):
                                queue.append({**dependency, "_path": parent_path + (str(dependency_name),)})
                for item in queue:
                    rel_parts = [safe(str(p)) for p in item.get("_path", ())]
                    rel = Path(asset_type) / safe(asset_id) / Path(*rel_parts)
                    target = root / rel
                    status = download(item, target)
                    state["files"][rel.as_posix()] = {
                        "asset_id": asset_id,
                        "type": asset_type,
                        "size": target.stat().st_size,
                        "md5": digest(target),
                        "status": status,
                        "source_url": item.get("url"),
                    }
                state["unavailable"].pop(asset_id, None)
            except Exception as exc:
                state["unavailable"][asset_id] = str(exc)
            state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (root / "catalog").mkdir(exist_ok=True)
        (root / "catalog" / f"{asset_type}.json").write_text(
            json.dumps(assets, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        (root / "catalog" / f"{asset_type}-taxonomy.json").write_text(
            json.dumps(taxonomies[asset_type], indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    (root / "catalog" / "all-assets.json").write_text(
        json.dumps(catalogs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    state["summary"] = {
        "catalog_assets": {kind: len(catalogs[kind]) for kind in catalogs},
        "verified_files": len(state["files"]),
        "unavailable_assets": len(state["unavailable"]),
        "note": "A complete mirror means every file URL exposed by the public API at run time. Key-gated early-access files, removed assets, and staging assets cannot be mirrored without access.",
    }
    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(state["summary"], indent=2))
    if state["unavailable"]:
        print("Some assets were unavailable; see mirror-manifest.json.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

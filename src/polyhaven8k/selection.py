"""Select preferred or every downloadable file from Poly Haven's file tree."""
from __future__ import annotations
import re
from typing import Any
RESOLUTION = re.compile(r"^(\d+(?:\.\d+)?)k$", re.IGNORECASE)

def _resolution_key(key: str) -> float | None:
    match = RESOLUTION.match(key)
    return float(match.group(1)) if match else None

def collect_files(node: Any, path: tuple[str, ...] = ()) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(node, dict):
        if isinstance(node.get("url"), str):
            found.append({**node, "_path": path})
        else:
            for key, value in node.items():
                found.extend(collect_files(value, path + (str(key),)))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            found.extend(collect_files(value, path + (str(index),)))
    return found

def select_files(tree: dict[str, Any], all_variants: bool = False) -> tuple[list[dict[str, Any]], str]:
    """Prefer exact 8K, else highest labelled resolution; optionally return all variants."""
    all_files = collect_files(tree)
    if not all_files:
        return [], "not exposed"
    if all_variants:
        return all_files, "all available variants"
    resolutions = {
        value for item in all_files for part in item["_path"]
        if (value := _resolution_key(part)) is not None
    }
    if not resolutions:
        return all_files, "not labelled"
    chosen = 8.0 if 8.0 in resolutions else max(resolutions)
    selected = [item for item in all_files if any(_resolution_key(part) == chosen for part in item["_path"])]
    return selected, f"{chosen:g}K"

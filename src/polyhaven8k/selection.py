"""Select files from Poly Haven's nested file listing."""

from __future__ import annotations

import re
from typing import Any

RESOLUTION = re.compile(r"^(\d+(?:\.\d+)?)k$", re.IGNORECASE)


def _resolution_key(key: str) -> float | None:
    match = RESOLUTION.match(key)
    return float(match.group(1)) if match else None


def _collect(node: Any, path: tuple[str, ...] = ()) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    if isinstance(node, dict):
        if isinstance(node.get("url"), str):
            found.append({**node, "_path": path})
        else:
            for key, value in node.items():
                found.extend(_collect(value, path + (str(key),)))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            found.extend(_collect(value, path + (str(index),)))
    return found


def select_files(tree: dict[str, Any]) -> tuple[list[dict[str, Any]], str]:
    """Prefer 8k; if absent, choose the highest resolution folder available."""
    all_files = _collect(tree)
    if not all_files:
        return [], "not exposed"

    resolutions: set[float] = set()
    for item in all_files:
        for part in item["_path"]:
            value = _resolution_key(part)
            if value is not None:
                resolutions.add(value)

    if not resolutions:
        return all_files, "not labelled"

    chosen = 8.0 if 8.0 in resolutions else max(resolutions)
    selected = [
        item for item in all_files
        if any(_resolution_key(part) == chosen for part in item["_path"])
    ]
    return selected, f"{chosen:g}K"

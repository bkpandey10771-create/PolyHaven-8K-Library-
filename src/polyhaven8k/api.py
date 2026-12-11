"""Small standard-library client for the official Poly Haven API."""

from __future__ import annotations

import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API = "https://api.polyhaven.com"
USER_AGENT = "PolyHaven8KLibrary/1.0 (GitHub: bkpandey10771-create/PolyHaven-8K-Library-)"


class APIError(RuntimeError):
    """Raised when the Poly Haven API cannot be used."""


def get_json(path: str, params: dict[str, str] | None = None) -> Any:
    query = "?" + urllib.parse.urlencode(params) if params else ""
    request = urllib.request.Request(
        f"{API}{path}{query}",
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise APIError(f"Poly Haven API request failed: {exc}") from exc


def get_assets(asset_type: str = "all") -> dict[str, Any]:
    params = {} if asset_type == "all" else {"type": asset_type}
    data = get_json("/assets", params)
    if not isinstance(data, dict):
        raise APIError("Unexpected /assets response: expected an object.")
    return data


def get_files(asset_id: str) -> dict[str, Any]:
    data = get_json(f"/files/{urllib.parse.quote(asset_id, safe='')}")
    if not isinstance(data, dict):
        raise APIError(f"Unexpected file listing for {asset_id!r}.")
    return data

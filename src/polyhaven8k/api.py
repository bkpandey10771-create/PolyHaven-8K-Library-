"""Client for the official Poly Haven API (v2 first, legacy fallback)."""
from __future__ import annotations
import json, os, urllib.error, urllib.parse, urllib.request
from typing import Any

API = "https://api.polyhaven.com"
USER_AGENT = "PolyHaven8KLibrary/3.0 (GitHub: bkpandey10771-create/PolyHaven-8K-Library-)"

class APIError(RuntimeError):
    def __init__(self, message: str, status: int | None = None):
        super().__init__(message); self.status = status

def get_json(path: str, params: dict[str, str] | None = None, *, keyed: bool = False) -> Any:
    query = "?" + urllib.parse.urlencode(params) if params else ""
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    key = os.getenv("POLYHAVEN_API_KEY", "").strip()
    if keyed and key: headers["Authorization"] = f"Bearer {key}"
    request = urllib.request.Request(f"{API}{path}{query}", headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:1000]
        raise APIError(f"Poly Haven API returned HTTP {exc.code}: {detail}", exc.code) from exc
    except (urllib.error.URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise APIError(f"Poly Haven API request failed: {exc}") from exc
    if isinstance(payload, dict) and "data" in payload and "message" in payload:
        return payload["data"]
    return payload

def get_assets(asset_type: str = "all", filters: dict[str, str] | None = None) -> dict[str, Any]:
    if asset_type not in {"all", "hdris", "textures", "models"}:
        raise ValueError("asset_type must be all, hdris, textures, or models")
    params = {"type": asset_type, **(filters or {})}
    try: data = get_json("/v2/assets", params)
    except APIError as exc:
        if exc.status not in (404, 405): raise
        legacy = {"type": asset_type, **(filters or {})}
        data = get_json("/assets", legacy)
    if not isinstance(data, dict): raise APIError("Unexpected asset catalog response; expected an object.")
    return data

def get_files(asset_id: str) -> dict[str, Any]:
    safe_id = urllib.parse.quote(asset_id, safe="")
    try: data = get_json(f"/v2/files/{safe_id}")
    except APIError as exc:
        if exc.status == 403 and os.getenv("POLYHAVEN_API_KEY"):
            data = get_json(f"/v2/ea/files/{safe_id}", keyed=True)
        elif exc.status in (404, 405): data = get_json(f"/files/{safe_id}")
        else: raise
    if not isinstance(data, dict): raise APIError(f"Unexpected file listing for {asset_id!r}.")
    return data

def get_asset_info(asset_id: str) -> dict[str, Any]:
    safe_id = urllib.parse.quote(asset_id, safe="")
    try: data = get_json(f"/v2/info/{safe_id}")
    except APIError as exc:
        if exc.status not in (404, 405): raise
        data = get_assets().get(asset_id)
    if not isinstance(data, dict): raise APIError(f"Asset {asset_id!r} was not found.")
    return data

def search_assets(query: str, asset_type: str = "all", limit: int = 50) -> dict[str, Any]:
    if not query.strip(): raise ValueError("Search query cannot be empty.")
    if len(query) > 100: raise ValueError("Search query must be 100 characters or fewer.")
    if asset_type not in {"all", "hdris", "textures", "models"}: raise ValueError("Invalid asset type.")
    if not 1 <= limit <= 100: raise ValueError("limit must be 1..100")
    params = {"q": query.strip(), "limit": str(limit)}
    if asset_type != "all": params["type"] = asset_type
    return get_json("/v2/search", params)

def get_taxonomy(asset_type: str) -> dict[str, Any]:
    if asset_type not in {"hdris", "textures", "models"}: raise ValueError("Taxonomy requires hdris, textures, or models.")
    try: data = get_json(f"/v2/taxonomy/{asset_type}")
    except APIError as exc:
        if exc.status not in (404, 405): raise
        data = {"type": asset_type, "categories": get_json(f"/categories/{asset_type}")}
    if not isinstance(data, dict): raise APIError("Unexpected taxonomy response.")
    return data

def get_categories(asset_type: str = "all") -> dict[str, Any]:
    if asset_type not in {"all", "hdris", "textures", "models"}: raise ValueError("Invalid asset type.")
    return get_json(f"/v2/categories/{asset_type}")

def get_similar(asset_id: str, limit: int = 20) -> Any:
    if not 1 <= limit <= 100: raise ValueError("limit must be 1..100")
    safe_id = urllib.parse.quote(asset_id, safe="")
    return get_json(f"/v2/similar/{safe_id}", {"num": str(min(limit, 50))})

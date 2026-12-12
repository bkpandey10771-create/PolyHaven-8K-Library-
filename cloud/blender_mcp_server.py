"""Authenticated remote MCP gateway for a cloud-hosted Blender executable.

This server is intended for a private Colab/VM runtime. Protect it with a long random
bearer token. execute_blender_python is intentionally powerful: anyone with the token
can run Python inside the isolated Blender workspace.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

BLENDER = os.environ.get("BLENDER_EXECUTABLE", "blender")
WORKSPACE = Path(os.environ.get("BLENDER_WORKSPACE", "/content/blender-workspace")).resolve()
TOKEN = os.environ.get("BLENDER_MCP_TOKEN", "")
HOST = os.environ.get("MCP_HOST", "0.0.0.0")
PORT = int(os.environ.get("MCP_PORT", "8000"))
TIMEOUT = int(os.environ.get("BLENDER_TOOL_TIMEOUT", "900"))
BLEND_FILE = WORKSPACE / "current.blend"
WORKSPACE.mkdir(parents=True, exist_ok=True)


def _workspace_path(relative_path: str) -> Path:
    """Resolve a user-supplied path without allowing workspace traversal."""
    candidate = Path(relative_path)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError("Use a workspace-relative path without '..'.")
    resolved = (WORKSPACE / candidate).resolve()
    if resolved != WORKSPACE and WORKSPACE not in resolved.parents:
        raise ValueError("Path escapes the Blender workspace.")
    return resolved


def _tool_callable(tool: Any) -> Any:
    """MCP SDK versions may expose decorated tools as FunctionTool wrappers."""
    return getattr(tool, "fn", tool)

if len(TOKEN) < 32:
    raise RuntimeError("Set BLENDER_MCP_TOKEN to a random secret of at least 32 characters.")

mcp = FastMCP("Cloud Blender Control", instructions=(
    "You control a real Blender process in a remote cloud workspace. "
    "Use inspect_blender_scene before editing. Use execute_blender_python for any bpy API "
    "capability, including modeling, sculpting, materials, nodes, rigging, animation, "
    "geometry nodes, simulations, compositing, UVs, cameras, lights and rendering. "
    "The current .blend is persisted after successful edits. Render output is saved in workspace."
))

class TokenMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path.rstrip("/") == "/mcp":
            supplied = request.headers.get("authorization", "")
            if supplied != f"Bearer {TOKEN}":
                return JSONResponse({"error": "Unauthorized"}, status_code=401)
        return await call_next(request)

def _run_blender(code: str, timeout: int | None = None) -> dict[str, Any]:
    script = None
    try:
        with tempfile.NamedTemporaryFile("w", suffix=".py", encoding="utf-8", delete=False,
                                         dir=str(WORKSPACE)) as handle:
            script = Path(handle.name)
            handle.write("import bpy, json, os, math, mathutils, pathlib, traceback\n")
            handle.write(f"workspace = pathlib.Path({str(WORKSPACE)!r})\n")
            handle.write(f"blend_file = pathlib.Path({str(BLEND_FILE)!r})\n")
            if BLEND_FILE.exists():
                handle.write(f"bpy.ops.wm.open_mainfile(filepath={str(BLEND_FILE)!r})\n")
            handle.write("\ntry:\n")
            handle.write("\n".join("    " + line for line in code.splitlines()))
            handle.write("\nexcept Exception:\n    traceback.print_exc()\n    raise\n")
        cmd = [BLENDER, "--background"]
        if BLEND_FILE.exists():
            cmd.append(str(BLEND_FILE))
        cmd += ["--python", str(script)]
        proc = subprocess.run(cmd, cwd=str(WORKSPACE), text=True, capture_output=True,
                              timeout=timeout or TIMEOUT)
        output = (proc.stdout + "\n" + proc.stderr)[-24000:]
        if proc.returncode != 0:
            return {"ok": False, "return_code": proc.returncode, "log": output}
        return {"ok": True, "log": output, "blend_file": str(BLEND_FILE) if BLEND_FILE.exists() else None}
    except subprocess.TimeoutExpired as exc:
        return {"ok": False, "error": f"Blender timed out after {exc.timeout} seconds."}
    except FileNotFoundError:
        return {"ok": False, "error": f"Blender executable not found: {BLENDER}"}
    finally:
        if script:
            script.unlink(missing_ok=True)

@mcp.tool()
def inspect_blender_scene() -> dict[str, Any]:
    """Inspect current scene, objects, materials, cameras, render settings and active frame."""
    code = """
scene = bpy.context.scene
result = {
  "scene": scene.name, "frame": scene.frame_current,
  "frame_range": [scene.frame_start, scene.frame_end], "fps": scene.render.fps,
  "resolution": [scene.render.resolution_x, scene.render.resolution_y],
  "engine": scene.render.engine,
  "objects": [{"name": o.name, "type": o.type, "location": list(o.location),
               "dimensions": list(o.dimensions), "visible": o.visible_get()} for o in scene.objects],
  "materials": [m.name for m in bpy.data.materials],
  "cameras": [o.name for o in scene.objects if o.type == "CAMERA"],
  "world": scene.world.name if scene.world else None
}
print("BLENDER_RESULT=" + json.dumps(result))
"""
    return _run_blender(code)

@mcp.tool()
def execute_blender_python(code: str, save: bool = True, timeout_seconds: int = 900) -> dict[str, Any]:
    """Run Blender Python API code in the cloud. Full bpy API access; edits persist when save=true.

    Available globals: bpy, math, mathutils, pathlib, os, json, workspace, blend_file.
    Example: obj=bpy.context.active_object; obj.name='Hero'; obj.location.x=2
    """
    if not code.strip():
        return {"ok": False, "error": "Code is empty."}
    if len(code) > 60000:
        return {"ok": False, "error": "Code exceeds 60,000 characters."}
    tail = "\nif " + repr(bool(save)) + ":\n    bpy.ops.wm.save_as_mainfile(filepath=str(blend_file))\n"
    return _run_blender(code + tail, max(30, min(int(timeout_seconds), TIMEOUT)))

@mcp.tool()
def run_blender_operator(operator: str, arguments: dict[str, Any] | None = None,
                          save: bool = True) -> dict[str, Any]:
    """Run a Blender bpy.ops operator, e.g. mesh.primitive_cube_add or object.shade_smooth."""
    if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*\.[a-zA-Z_][a-zA-Z0-9_]*", operator):
        return {"ok": False, "error": "Operator must use category.operator format."}
    category, name = operator.split(".", 1)
    args = json.dumps(arguments or {})
    code = f"""
op = getattr(getattr(bpy.ops, {category!r}), {name!r})
result = op(**json.loads({args!r}))
print("BLENDER_OPERATOR_RESULT=" + json.dumps(sorted(result)))
if {bool(save)!r}: bpy.ops.wm.save_as_mainfile(filepath=str(blend_file))
"""
    return _run_blender(code)

@mcp.tool()
def list_blender_operators(category: str = "", search: str = "", limit: int = 250) -> dict[str, Any]:
    """Discover Blender operators by category and optional name search; use before unfamiliar ops."""
    if category and not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", category):
        return {"ok": False, "error": "Invalid category."}
    code = f"""
cats = [({category!r}, getattr(bpy.ops, {category!r}, None))] if {bool(category)!r} else [
 (n, getattr(bpy.ops,n)) for n in dir(bpy.ops) if not n.startswith("_")]
items=[]
for cat, group in cats:
 if group is None: continue
 for op in dir(group):
  if op.startswith("_"): continue
  full=cat+"."+op
  if {search.lower()!r} in full.lower(): items.append(full)
items=sorted(items)[:{max(1,min(int(limit),1000))}]
print("BLENDER_RESULT="+json.dumps({{"count":len(items),"operators":items}}))
"""
    return _run_blender(code)

@mcp.tool()
def save_blender_project(filename: str = "project.blend") -> dict[str, Any]:
    """Save the current Blender file under a workspace-relative filename."""
    safe = Path(filename)
    if safe.is_absolute() or ".." in safe.parts or safe.suffix.lower() != ".blend":
        return {"ok": False, "error": "Use a workspace-relative .blend filename without '..'."}
    target = (WORKSPACE / safe).resolve()
    if WORKSPACE not in target.parents:
        return {"ok": False, "error": "Path escapes workspace."}
    return _run_blender(f"bpy.ops.wm.save_as_mainfile(filepath={str(target)!r})")

@mcp.tool()
def render_blender_scene(animation: bool = False, frame: int = 1,
                         output_path: str = "//renders/cloud_render",
                         engine: str = "", device: str = "CPU",
                         resolution_percent: int = 100) -> dict[str, Any]:
    """Render still or animation. GPU requires a supported GPU driver/runtime; CPU is fallback."""
    if device.upper() not in {"CPU", "GPU"}:
        return {"ok": False, "error": "device must be CPU or GPU"}
    if not 1 <= resolution_percent <= 100:
        return {"ok": False, "error": "resolution_percent must be 1..100"}
    code = f"""
scene=bpy.context.scene
if {engine!r}: scene.render.engine={engine!r}
scene.render.resolution_percentage={int(resolution_percent)}
scene.render.filepath={output_path!r}
if scene.render.engine == "CYCLES":
 scene.cycles.device={device.upper()!r}
 if {device.upper()!r} == "GPU":
  prefs=bpy.context.preferences.addons.get("cycles")
  if not prefs: raise RuntimeError("Cycles preferences unavailable")
  found=False
  for backend in ("OPTIX","CUDA","HIP","ONEAPI","METAL"):
   try:
    prefs.preferences.compute_device_type=backend
    prefs.preferences.get_devices()
    devs=list(prefs.preferences.devices)
    if any(d.type != "CPU" for d in devs):
     for d in devs: d.use=(d.type != "CPU")
     found=True
     break
   except Exception: pass
  if not found: raise RuntimeError("No supported GPU detected; retry with CPU.")
if {bool(animation)!r}:
 bpy.ops.render.render(animation=True)
else:
 scene.frame_set({int(frame)})
 bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(blend_file))
print("RENDER_OUTPUT="+scene.render.filepath)
"""
    return _run_blender(code, TIMEOUT)

@mcp.tool()
def list_blender_workspace() -> dict[str, Any]:
    """List files available in the cloud Blender workspace."""
    items=[]
    for p in sorted(WORKSPACE.rglob("*")):
        if p.is_file() and len(items)<1000:
            items.append({"path":str(p.relative_to(WORKSPACE)),"size_bytes":p.stat().st_size})
    return {"workspace":str(WORKSPACE),"files":items}



@mcp.tool()
def list_blender_addons(search: str = "", limit: int = 300) -> dict[str, Any]:
    """List add-ons available in this Blender installation and show which are enabled."""
    code = f"""
import addon_utils
needle={search.lower()!r}
modules=[]
for mod in addon_utils.modules():
 name=getattr(mod,"__name__","")
 if needle and needle not in name.lower() and needle not in str(getattr(mod,"bl_info",{{}}).get("name","")).lower():
  continue
 info=getattr(mod,"bl_info",{{}})
 modules.append({{"module":name,"name":info.get("name",name),"version":info.get("version"),
                 "enabled":bool(addon_utils.check(name)[1])}})
modules=sorted(modules,key=lambda x:x["name"].lower())[:{max(1,min(int(limit),1000))}]
print("BLENDER_RESULT="+json.dumps({{"count":len(modules),"addons":modules}}))
"""
    return _run_blender(code)


@mcp.tool()
def enable_blender_addon(module: str, enable: bool = True) -> dict[str, Any]:
    """Enable or disable an add-on already present in this Blender installation."""
    if not re.fullmatch(r"[A-Za-z0-9_.]+", module):
        return {"ok": False, "error": "Invalid add-on module name."}
    code = f"""
import addon_utils
if {bool(enable)!r}:
 addon_utils.enable({module!r}, default_set=True, persistent=True)
else:
 addon_utils.disable({module!r}, default_set=True)
bpy.ops.wm.save_userpref()
print("BLENDER_ADDON_RESULT="+json.dumps({{"module":{module!r},"enabled":{bool(enable)!r}}}))
"""
    return _run_blender(code)

@mcp.tool()
def write_workspace_file(path: str, content_base64: str, append: bool = False) -> dict[str, Any]:
    """Upload a file chunk into the cloud workspace using base64. Use append=true for later chunks."""
    import base64
    try:
        target = _workspace_path(path)
        raw = base64.b64decode(content_base64, validate=True)
        if len(raw) > 4 * 1024 * 1024:
            return {"ok": False, "error": "Each upload chunk is limited to 4 MiB."}
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("ab" if append else "wb") as stream:
            stream.write(raw)
        return {"ok": True, "path": str(target.relative_to(WORKSPACE)), "bytes_written": len(raw),
                "total_bytes": target.stat().st_size}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@mcp.tool()
def read_workspace_file_chunk(path: str, offset: int = 0, length: int = 2 * 1024 * 1024) -> dict[str, Any]:
    """Download a workspace file in base64 chunks (maximum 2 MiB per call)."""
    import base64
    try:
        target = _workspace_path(path)
        if not target.is_file():
            return {"ok": False, "error": "File not found."}
        if offset < 0 or not 1 <= length <= 2 * 1024 * 1024:
            return {"ok": False, "error": "offset must be >= 0 and length must be 1..2 MiB."}
        with target.open("rb") as stream:
            stream.seek(offset)
            data = stream.read(length)
        return {"ok": True, "path": str(target.relative_to(WORKSPACE)), "offset": offset,
                "bytes_read": len(data), "total_bytes": target.stat().st_size,
                "eof": offset + len(data) >= target.stat().st_size,
                "content_base64": base64.b64encode(data).decode("ascii")}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}

@mcp.tool()
def get_blender_capabilities() -> dict[str, Any]:
    """Return Blender version, enabled render engines, devices and available add-ons."""
    code = """
scene=bpy.context.scene
cycles=bpy.context.preferences.addons.get("cycles")
devices=[]
if cycles:
 try:
  cycles.preferences.get_devices()
  devices=[{"name":d.name,"type":d.type} for d in cycles.preferences.devices]
 except Exception: pass
result={"version":bpy.app.version_string,"background":bpy.app.background,
 "engines":[e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items],
 "cycles_devices":devices,"addons":sorted(bpy.context.preferences.addons.keys())}
print("BLENDER_RESULT="+json.dumps(result))
"""
    return _run_blender(code)


# Poly Haven tools are exposed on the same remote endpoint so Claude can find/download
# source assets and then import them into the active cloud Blender workspace.
from polyhaven8k.api import get_assets as _ph_get_assets

@mcp.tool()
def polyhaven_list_assets(asset_type: str = "all", offset: int = 0, limit: int = 200):
    """Page through the complete live public Poly Haven catalogue (HDRIs, textures, models)."""
    if asset_type not in {"all", "hdris", "textures", "models"}:
        return {"ok": False, "error": "asset_type must be all, hdris, textures, or models"}
    if offset < 0 or not 1 <= limit <= 500:
        return {"ok": False, "error": "offset must be >= 0 and limit must be 1..500"}
    catalogue = _ph_get_assets(asset_type)
    ordered = sorted(catalogue.items())
    page = ordered[offset:offset + limit]
    return {
        "asset_type": asset_type,
        "total_assets": len(ordered),
        "offset": offset,
        "returned": len(page),
        "next_offset": offset + len(page) if offset + len(page) < len(ordered) else None,
        "assets": [{"id": asset_id, **metadata} for asset_id, metadata in page],
        "scope": "public API catalogue visible to this runtime; access-restricted early-access files and staging assets are excluded"
    }

from polyhaven8k.mcp_server import (
    search_assets as _ph_search, inspect_asset as _ph_inspect,
    get_asset_taxonomy as _ph_taxonomy, get_category_counts as _ph_categories,
    find_similar_assets as _ph_similar, download_asset as _ph_download,
    bulk_download_assets as _ph_bulk_download,
    validate_video_scene_plan as _ph_validate_scene,
)

@mcp.tool()
def polyhaven_search_assets(query: str = "", asset_type: str = "all", limit: int = 50,
                            category: str = "", tag: str = "", sort: str = "relevance"):
    """Search Poly Haven HDRIs, PBR textures and 3D models."""
    return _tool_callable(_ph_search)(query, asset_type, limit, category, tag, sort)

@mcp.tool()
def polyhaven_inspect_asset(asset_id: str, all_variants: bool = False):
    """Inspect Poly Haven asset files, resolutions, formats and dependencies."""
    return _tool_callable(_ph_inspect)(asset_id, all_variants)

@mcp.tool()
def polyhaven_download_asset(asset_id: str, output_directory: str = "assets",
                             all_variants: bool = False):
    """Download a Poly Haven asset and dependencies into the cloud Blender workspace."""
    target = _workspace_path(output_directory)
    return _tool_callable(_ph_download)(asset_id, str(target), all_variants)

@mcp.tool()
def polyhaven_bulk_download_assets(asset_type: str = "all",
                                   output_directory: str = "assets",
                                   all_variants: bool = False, confirm_large_download: bool = False,
                                   limit: int = 0):
    """Bulk download Poly Haven assets; explicit confirmation required."""
    target = _workspace_path(output_directory)
    return _tool_callable(_ph_bulk_download)(asset_type, str(target), all_variants, confirm_large_download, limit)

@mcp.tool()
def polyhaven_asset_taxonomy(asset_type: str):
    """Get Poly Haven category taxonomy and attribute schema."""
    return _tool_callable(_ph_taxonomy)(asset_type)

@mcp.tool()
def polyhaven_category_counts(asset_type: str = "all"):
    """Get Poly Haven asset category counts."""
    return _tool_callable(_ph_categories)(asset_type)

@mcp.tool()
def polyhaven_find_similar_assets(asset_id: str, limit: int = 20):
    """Find Poly Haven assets similar to a selected asset."""
    return _tool_callable(_ph_similar)(asset_id, limit)

@mcp.tool()
def validate_video_scene_plan(scene_spec: dict[str, Any]):
    """Validate a scene plan before creating or rendering it in Blender."""
    return _tool_callable(_ph_validate_scene)(scene_spec)

async def _health_endpoint(request: Request):
    """Unauthenticated liveness probe for Docker/Caddy; exposes no secrets."""
    blender_ok = Path(BLENDER).is_file() if os.path.sep in BLENDER else __import__("shutil").which(BLENDER) is not None
    workspace_ok = WORKSPACE.exists() and os.access(WORKSPACE, os.W_OK)
    status = 200 if blender_ok and workspace_ok else 503
    return JSONResponse({
        "status": "ok" if status == 200 else "degraded",
        "blender_executable_available": blender_ok,
        "workspace_writable": workspace_ok,
    }, status_code=status)


def main() -> None:
    app = mcp.streamable_http_app()
    app.add_middleware(TokenMiddleware)
    app.add_route("/health", _health_endpoint, methods=["GET"])
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT, log_level="info")

if __name__ == "__main__":
    main()

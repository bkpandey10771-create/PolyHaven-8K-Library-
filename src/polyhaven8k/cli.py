"""CLI for browsing, indexing, and downloading Poly Haven assets."""
from __future__ import annotations
import argparse, hashlib, json, re, sys, urllib.error, urllib.request
from pathlib import Path
from typing import Any
from . import __version__
from .api import APIError, USER_AGENT, get_assets, get_files
from .selection import select_files

def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._") or "asset"

def human_size(value: Any) -> str:
    try: size = float(value)
    except (TypeError, ValueError): return "unknown size"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB": return f"{size:.1f} {unit}"
        size /= 1024
    return "unknown size"

def list_assets(args: argparse.Namespace) -> int:
    assets = get_assets(args.type)
    matches = [(i, v) for i, v in assets.items() if args.search.lower() in (i + " " + str(v.get("name", ""))).lower()]
    print(f"{len(matches)} matching assets (live Poly Haven catalog)")
    for asset_id, info in sorted(matches): print(f"{asset_id:36} {info.get('name', '')}")
    return 0

def inspect(asset_id: str, all_variants: bool = False):
    tree = get_files(asset_id)
    selected, resolution = select_files(tree, all_variants=all_variants)
    return tree, selected, resolution

def info_asset(args: argparse.Namespace) -> int:
    _, selected, resolution = inspect(args.asset_id, args.all_variants)
    print(f"Asset: {args.asset_id}\nSelection: {resolution}\nFiles: {len(selected)}")
    for item in selected:
        print(f"  {'/'.join(item.get('_path', []))}  {human_size(item.get('size'))}")
        for name, dep in (item.get("includes") or {}).items():
            if isinstance(dep, dict): print(f"    dependency: {name}  {human_size(dep.get('size'))}")
    if not selected: print("No downloadable file URLs were returned.")
    return 0

def download_one(item: dict[str, Any], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    offset = partial.stat().st_size if partial.exists() else 0
    headers = {"User-Agent": USER_AGENT}
    if offset: headers["Range"] = f"bytes={offset}-"
    request = urllib.request.Request(item["url"], headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            append = offset > 0 and getattr(response, "status", 200) == 206
            if offset and not append: offset = 0
            with partial.open("ab" if append else "wb") as output:
                while chunk := response.read(1024 * 1024): output.write(chunk)
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"Download failed for {item['url']}: {exc}") from exc
    expected = item.get("md5")
    if expected:
        digest = hashlib.md5()
        with partial.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""): digest.update(chunk)
        if digest.hexdigest().lower() != str(expected).lower():
            raise RuntimeError(f"MD5 mismatch for {destination.name}; partial file retained.")
    partial.replace(destination)

def _destination(root: Path, item: dict[str, Any]) -> Path:
    parts = [safe_name(str(p)) for p in item.get("_path", ())]
    return root.joinpath(*(parts[:-1] if parts else []), parts[-1] if parts else "download")

def download_asset(asset_id: str, output: str, all_variants: bool = False) -> tuple[int, int]:
    _, selected, resolution = inspect(asset_id, all_variants)
    if not selected: return 0, 0
    root = Path(output).expanduser() / safe_name(asset_id)
    print(f"{asset_id}: {resolution}; {len(selected)} primary files")
    count = 0
    for item in selected:
        target = _destination(root, item)
        download_one(item, target); count += 1
        includes = item.get("includes", {})
        if isinstance(includes, dict):
            for name, dep in includes.items():
                if isinstance(dep, dict) and isinstance(dep.get("url"), str):
                    dep_target = target.parent / safe_name(str(name))
                    download_one(dep, dep_target); count += 1
    return count, sum(int(x.get("size") or 0) for x in selected)

def download_command(args: argparse.Namespace) -> int:
    count, _ = download_asset(args.asset_id, args.output, args.all_variants)
    print(f"Downloaded {count} files.")
    return 0 if count else 2

def load_download_manifest(path: Path) -> dict[str, dict[str, Any]]:
    """Load and validate a resumable bulk-download manifest."""
    if not path.exists():
        return {"completed": {}, "failed": {}}
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"Cannot read download manifest {path}: {exc}") from exc
    if not isinstance(manifest, dict) or any(
        not isinstance(manifest.get(key), dict) for key in ("completed", "failed")
    ):
        raise RuntimeError(
            f"Invalid download manifest {path}: expected object fields 'completed' and 'failed'. "
            "Move the damaged manifest aside before retrying."
        )
    return manifest


def save_download_manifest(path: Path, manifest: dict[str, Any]) -> None:
    """Atomically persist manifest updates so interruption cannot truncate the file."""
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    temporary.replace(path)


def bulk_download(args: argparse.Namespace) -> int:
    if args.limit < 0:
        raise ValueError("--limit must be zero or greater")
    if not args.dry_run and not args.confirm:
        raise ValueError("Bulk downloads require explicit confirmation: add --confirm after reviewing a --dry-run.")
    assets = get_assets(args.type)
    ids = sorted(assets)
    if args.limit: ids = ids[:args.limit]
    print(f"Assets queued: {len(ids)} | type={args.type} | all_variants={args.all_variants}")
    if args.dry_run:
        for asset_id in ids: print(f"  {asset_id} — {assets[asset_id].get('name', '')}")
        print("Dry run only; no files downloaded.")
        return 0
    manifest_path = Path(args.output).expanduser() / "polyhaven-download-manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest = load_download_manifest(manifest_path)
    for index, asset_id in enumerate(ids, 1):
        if asset_id in manifest["completed"]:
            print(f"[{index}/{len(ids)}] skip completed {asset_id}")
            continue
        try:
            count, size = download_asset(asset_id, args.output, args.all_variants)
            manifest["completed"][asset_id] = {"files": count, "listed_bytes": size}
            manifest["failed"].pop(asset_id, None)
        except Exception as exc:
            manifest["failed"][asset_id] = str(exc)
            print(f"FAILED {asset_id}: {exc}", file=sys.stderr)
        save_download_manifest(manifest_path, manifest)
    print(f"Bulk run finished. Completed: {len(manifest['completed'])}; failed: {len(manifest['failed'])}")
    print(f"Manifest: {manifest_path}")
    return 1 if manifest["failed"] else 0

def write_catalog(args: argparse.Namespace) -> int:
    assets = get_assets(args.type)
    target = Path(args.output); target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(assets, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(assets)} asset records to {target}")
    return 0

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="polyhaven", description=f"Poly Haven asset browser/downloader v{__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    listing = sub.add_parser("list"); listing.add_argument("--type", choices=("all","hdris","textures","models"), default="all"); listing.add_argument("--search", default=""); listing.set_defaults(func=list_assets)
    details = sub.add_parser("info"); details.add_argument("asset_id"); details.add_argument("--all-variants", action="store_true"); details.set_defaults(func=info_asset)
    download = sub.add_parser("download"); download.add_argument("asset_id"); download.add_argument("--output", default="PolyHaven-Downloads"); download.add_argument("--all-variants", action="store_true"); download.set_defaults(func=download_command)
    bulk = sub.add_parser("bulk-download", help="Download every released asset in a category; very large")
    bulk.add_argument("--type", choices=("all","hdris","textures","models"), default="all")
    bulk.add_argument("--output", default="PolyHaven-Downloads"); bulk.add_argument("--all-variants", action="store_true")
    bulk.add_argument("--limit", type=int, default=0, help="Optional maximum number of assets")
    bulk.add_argument("--dry-run", action="store_true", help="List the queue without downloading")
    bulk.add_argument("--confirm", action="store_true", help="Confirm the bulk download after reviewing a dry run")
    bulk.set_defaults(func=bulk_download)
    catalog = sub.add_parser("catalog"); catalog.add_argument("--type", choices=("all","hdris","textures","models"), default="all"); catalog.add_argument("--output", default="catalog/assets.json"); catalog.set_defaults(func=write_catalog)
    return parser

def main() -> None:
    args = build_parser().parse_args()
    try: raise SystemExit(args.func(args))
    except (APIError, RuntimeError, OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr); raise SystemExit(1) from exc

if __name__ == "__main__": main()

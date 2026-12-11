"""Command-line interface for Poly Haven assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from . import __version__
from .api import APIError, USER_AGENT, get_assets, get_files
from .selection import select_files


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._") or "asset"


def human_size(value: Any) -> str:
    try:
        size = float(value)
    except (TypeError, ValueError):
        return "unknown size"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}"
        size /= 1024
    return "unknown size"


def list_assets(args: argparse.Namespace) -> int:
    assets = get_assets(args.type)
    matches = [
        (asset_id, info) for asset_id, info in assets.items()
        if args.search.lower() in (asset_id + " " + str(info.get("name", ""))).lower()
    ]
    print(f"{len(matches)} matching assets (live Poly Haven catalog)")
    for asset_id, info in sorted(matches):
        print(f"{asset_id:32} {info.get('name', '')}")
    return 0


def inspect(asset_id: str) -> tuple[dict[str, Any], list[dict[str, Any]], str]:
    files = get_files(asset_id)
    selected, resolution = select_files(files)
    return files, selected, resolution


def info_asset(args: argparse.Namespace) -> int:
    files, selected, resolution = inspect(args.asset_id)
    print(f"Asset: {args.asset_id}")
    print(f"Selected resolution: {resolution}")
    print(f"Selected files: {len(selected)}")
    for item in selected:
        print(f"  {item.get('_path')}  {human_size(item.get('size'))}")
    if not selected:
        print("No downloadable file URLs were returned for this asset.")
    return 0


def download_one(item: dict[str, Any], destination: Path) -> None:
    url = item["url"]
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    offset = partial.stat().st_size if partial.exists() else 0
    headers = {"User-Agent": USER_AGENT}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            append = offset > 0 and getattr(response, "status", 200) == 206
            if offset and not append:
                offset = 0
            mode = "ab" if append else "wb"
            with partial.open(mode) as output:
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"Download failed for {url}: {exc}") from exc

    expected = item.get("md5")
    if expected:
        digest = hashlib.md5()
        with partial.open("rb") as source:
            for chunk in iter(lambda: source.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest().lower() != str(expected).lower():
            raise RuntimeError(f"MD5 mismatch for {destination.name}; partial file kept for inspection.")
    partial.replace(destination)


def download_asset(args: argparse.Namespace) -> int:
    _, selected, resolution = inspect(args.asset_id)
    if not selected:
        print("No downloadable files found.", file=sys.stderr)
        return 2
    root = Path(args.output).expanduser() / safe_name(args.asset_id)
    print(f"Downloading {args.asset_id} — selected resolution: {resolution}")
    print(f"Files: {len(selected)} | destination: {root.resolve()}")
    for item in selected:
        parts = [safe_name(str(part)) for part in item.get("_path", ())]
        filename = parts[-1] if parts else "download"
        destination = root.joinpath(*parts[:-1], filename)
        print(f"  -> {destination}")
        download_one(item, destination)
    print("Download complete.")
    return 0


def write_catalog(args: argparse.Namespace) -> int:
    assets = get_assets(args.type)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(assets, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(assets)} asset records to {target}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="polyhaven",
        description=f"Poly Haven 8K-first asset browser/downloader v{__version__}",
        epilog="Powered by Poly Haven — https://polyhaven.com/our-api",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    listing = sub.add_parser("list", help="List assets from the live catalog")
    listing.add_argument("--type", choices=("all", "hdris", "textures", "models"), default="all")
    listing.add_argument("--search", default="", help="Search asset ID or display name")
    listing.set_defaults(func=list_assets)

    details = sub.add_parser("info", help="Show files and selected resolution for one asset")
    details.add_argument("asset_id")
    details.set_defaults(func=info_asset)

    download = sub.add_parser("download", help="Download one asset, preferring 8K")
    download.add_argument("asset_id")
    download.add_argument("--output", default="PolyHaven-Downloads")
    download.set_defaults(func=download_asset)

    catalog = sub.add_parser("catalog", help="Save live asset metadata as JSON")
    catalog.add_argument("--type", choices=("all", "hdris", "textures", "models"), default="all")
    catalog.add_argument("--output", default="catalog/assets.json")
    catalog.set_defaults(func=write_catalog)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        raise SystemExit(args.func(args))
    except (APIError, RuntimeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()

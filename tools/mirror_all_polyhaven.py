#!/usr/bin/env python3
"""Mirror every published Poly Haven asset locally (not into Git history).

Default: every model asset (one portable model file), every texture asset
(all maps at selected resolution), and every HDRI (one selected environment file).
Use --all-variants to fetch every file variant returned by the API.
"""
import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
UA = "PolyHavenLibraryMirror/1.0 (personal asset-library sync)"
KINDS = ("models", "textures", "hdris")


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))


def clean(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", str(s)).strip("._") or "asset"


def leaves(node, path=""):
    if isinstance(node, dict):
        if isinstance(node.get("url"), str):
            yield path, node
        else:
            for k, v in node.items():
                yield from leaves(v, f"{path}/{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from leaves(v, f"{path}/{i}")


def pick(kind, files, quality, all_variants):
    entries = list(leaves(files))
    if all_variants:
        return entries
    if kind == "textures":
        return [(p, f) for p, f in entries if quality.lower() in p.lower()]
    if kind == "hdris":
        matches = [(p, f) for p, f in entries
                   if quality.lower() in p.lower()
                   and (p.lower().endswith("/hdr") or p.lower().endswith("/exr"))]
        exr = [x for x in matches if x[0].lower().endswith("/exr")]
        return exr[:1] or matches[:1]
    for ext in (".glb", ".gltf", ".blend", ".fbx", ".obj"):
        matches = [(p, f) for p, f in entries if p.lower().endswith(ext)]
        if matches:
            return matches[:1]
    # Fallback: don't silently omit a model if the preferred formats aren't present.
    return entries[:1]


def fetch_file(url, dest, md5=None, retries=3):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        return "exists"
    for attempt in range(retries):
        tmp = dest.with_suffix(dest.suffix + ".part")
        digest = hashlib.md5()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=180) as r, tmp.open("wb") as out:
                while True:
                    chunk = r.read(1024 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
                    digest.update(chunk)
            if md5 and digest.hexdigest().lower() != md5.lower():
                raise ValueError("MD5 mismatch")
            tmp.replace(dest)
            return "downloaded"
        except Exception:
            tmp.unlink(missing_ok=True)
            if attempt + 1 == retries:
                raise
            time.sleep(2 ** attempt)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", default="polyhaven-mirror")
    ap.add_argument("--quality", choices=("1k", "2k", "4k", "8k"), default="2k")
    ap.add_argument("--types", nargs="+", choices=KINDS, default=list(KINDS))
    ap.add_argument("--all-variants", action="store_true",
                    help="Download every file variant/formats for every asset (very large).")
    ap.add_argument("--limit", type=int, default=0, help="Optional per-type asset limit for a test run.")
    args = ap.parse_args()

    root = Path(args.output)
    root.mkdir(parents=True, exist_ok=True)
    manifest = {"source": "Poly Haven", "api": API, "quality": args.quality,
                "all_variants": args.all_variants, "assets": []}
    total = 0
    for kind in args.types:
        print(f"Loading full {kind} catalog…")
        catalog = get_json(API + "/assets?" + urllib.parse.urlencode({"type": kind}))
        ids = sorted(catalog)
        if args.limit:
            ids = ids[:args.limit]
        print(f"{len(ids)} {kind} assets listed")
        for number, asset_id in enumerate(ids, 1):
            try:
                file_tree = get_json(API + "/files/" + urllib.parse.quote(asset_id))
                selected = pick(kind, file_tree, args.quality, args.all_variants)
                record = {"id": asset_id, "type": kind, "name": catalog[asset_id].get("name", asset_id),
                          "files": []}
                for nested, meta in selected:
                    parsed = urllib.parse.urlparse(meta["url"])
                    filename = clean(Path(parsed.path).name)
                    rel = Path(*[clean(x) for x in nested.split("/") if x])
                    target = root / kind / clean(asset_id) / rel / filename
                    status = fetch_file(meta["url"], target, meta.get("md5"))
                    record["files"].append({"path": str(target), "status": status,
                                            "bytes": meta.get("size"), "md5": meta.get("md5")})
                    total += 1
                manifest["assets"].append(record)
                if number % 25 == 0:
                    (root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                    print(f"{kind}: {number}/{len(ids)} assets; {total} files processed")
            except Exception as exc:
                print(f"FAILED {kind}/{asset_id}: {exc}", file=sys.stderr)
                manifest["assets"].append({"id": asset_id, "type": kind, "error": str(exc)})
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Finished: {total} files processed. Manifest: {root / 'manifest.json'}")
    print("Live API use requires visible 'Powered by Poly Haven' attribution.")
    print("This downloads to the machine running the script; it does not push binaries to GitHub.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

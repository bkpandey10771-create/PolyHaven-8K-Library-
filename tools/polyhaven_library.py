#!/usr/bin/env python3
"""Browse and download Poly Haven HDRIs, PBR textures, and 3D models."""
import argparse, hashlib, json, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
USER_AGENT = "PolyHaven-8K-Library/1.0 (asset browser)"
TYPES = ("hdris", "textures", "models")

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))

def safe_name(value):
    return re.sub(r"[^A-Za-z0-9._-]+", "_", value).strip("._") or "asset"

def catalog(asset_type):
    url = API + "/assets"
    if asset_type != "all":
        url += "?" + urllib.parse.urlencode({"type": asset_type})
    return get_json(url)

def search(query, asset_type):
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    found = []
    for asset_id, item in catalog(asset_type).items():
        haystack = " ".join([asset_id, item.get("name", ""), item.get("description", ""),
                             item.get("category", ""), " ".join(item.get("tags", []))]).lower()
        score = len(terms & set(re.findall(r"[a-z0-9]+", haystack)))
        if score:
            found.append((score, asset_id, item))
    return sorted(found, key=lambda x: (-x[0], -int(x[2].get("download_count", 0))))

def walk(node, prefix=""):
    if isinstance(node, dict):
        if isinstance(node.get("url"), str):
            yield prefix, node
        else:
            for key, value in node.items():
                yield from walk(value, f"{prefix}/{key}" if prefix else str(key))
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from walk(value, f"{prefix}/{i}")

def choose(asset_type, files, quality):
    leaves = list(walk(files))
    if asset_type == "hdris":
        hits = [(p, f) for p, f in leaves if quality in p.lower() and
                (p.lower().endswith("/exr") or p.lower().endswith("/hdr"))]
        exr = [x for x in hits if x[0].lower().endswith("/exr")]
        return exr[:1] or hits[:1]
    if asset_type == "textures":
        return [(p, f) for p, f in leaves if quality in p.lower()]
    for ext in (".glb", ".gltf", ".blend", ".fbx", ".obj"):
        hits = [(p, f) for p, f in leaves if p.lower().endswith(ext)]
        if hits:
            return hits
    return leaves

def download(url, dest, expected_md5=None):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        return "already present"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    tmp = dest.with_suffix(dest.suffix + ".part")
    digest = hashlib.md5()
    try:
        with urllib.request.urlopen(req, timeout=120) as response, tmp.open("wb") as out:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk: break
                out.write(chunk); digest.update(chunk)
        if expected_md5 and digest.hexdigest().lower() != expected_md5.lower():
            raise ValueError("MD5 checksum mismatch: " + dest.name)
        tmp.replace(dest)
        return "downloaded"
    except Exception:
        tmp.unlink(missing_ok=True)
        raise

def main():
    parser = argparse.ArgumentParser(description="Poly Haven complete asset browser/downloader")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("catalog"); p.add_argument("--type", choices=(*TYPES, "all"), default="all")
    p.add_argument("--output", default="assets/polyhaven/catalog.json")
    p = sub.add_parser("search"); p.add_argument("query")
    p.add_argument("--type", choices=(*TYPES, "all"), default="all"); p.add_argument("--limit", type=int, default=30)
    p = sub.add_parser("download"); p.add_argument("asset_id"); p.add_argument("--type", choices=TYPES, required=True)
    p.add_argument("--quality", choices=("1k", "2k", "4k", "8k"), default="2k")
    p.add_argument("--output", default="assets/polyhaven")
    args = parser.parse_args()
    try:
        if args.command == "catalog":
            data = catalog(args.type); output = Path(args.output); output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(data, indent=2), encoding="utf-8")
            print(f"Saved {len(data)} asset records to {output}")
        elif args.command == "search":
            rows = search(args.query, args.type)[:max(1, args.limit)]
            for score, asset_id, item in rows:
                print(f"{asset_id}\t{item.get('name','')}\t{item.get('category','')}\ttype={item.get('type','')}")
            print(f"{len(rows)} result(s) — Powered by Poly Haven")
        else:
            files = get_json(f"{API}/files/{urllib.parse.quote(args.asset_id)}")
            selected = choose(args.type, files, args.quality)
            if not selected:
                raise RuntimeError("No files matched; try another quality or inspect the asset files endpoint.")
            base = Path(args.output) / args.type / safe_name(args.asset_id)
            for nested, metadata in selected:
                filename = Path(urllib.parse.urlparse(metadata["url"]).path).name
                relative = Path(*[safe_name(x) for x in nested.split("/") if x])
                dest = base / relative / safe_name(filename)
                print(download(metadata["url"], dest, metadata.get("md5")) + ": " + str(dest))
            print("Powered by Poly Haven — https://polyhaven.com/")
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, RuntimeError) as exc:
        print("Poly Haven operation failed: " + str(exc), file=sys.stderr); return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

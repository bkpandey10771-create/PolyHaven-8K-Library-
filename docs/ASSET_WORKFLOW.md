# Asset workflow

## Catalog coverage
The live catalog is read from Poly Haven's v2 API. It exposes HDRIs, textures, and models, including metadata for public early-access assets. Staging assets are not listed by the public API. Early-access download URLs require an eligible API key; released files are available without one.

## HDRIs
Inspect the file tree and select HDR or EXR. Default mode prefers 8K, otherwise the highest labelled resolution. All-variants mode retrieves every resolution and exposed format.

## Textures
Download all maps at the chosen resolution (for example base color, roughness, normal, displacement) or use all-variants mode for every resolution/format. Not every asset contains every map.

## Models
Inspect model formats and dependencies. Blend/USD assets can expose included texture dependencies; the downloader fetches those dependencies when supplied by the API. A model's 8K designation refers to texture maps, not mesh topology.

## Downloading
One-asset downloads are supported. The bulk downloader can iterate the full released catalog, save a resumable per-asset manifest, and skip completed assets on reruns. Bulk downloads can be extremely large; use dry-run/limits first. This repository does not store the original binary library in Git.

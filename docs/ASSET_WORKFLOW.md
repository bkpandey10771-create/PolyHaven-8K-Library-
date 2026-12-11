# Asset workflow

## HDRIs
Search the HDRI catalog, inspect the file tree, then select the preferred image format (HDR or EXR) at 8K when available. HDRIs are environment maps for lighting and reflections.

## Textures
Inspect map names and resolution folders. Download the full selected-resolution map set so the material retains its available PBR channels (for example base color, roughness, normal, and displacement). Do not assume every asset has every map.

## Models
Inspect available model formats and included dependencies. Prefer a format compatible with the target application. A model's 8K designation applies to texture maps, not mesh topology.

## Downloads
The downloader stores files in a per-asset folder under the chosen output directory. Large files can require substantial time and storage. The entire Poly Haven library is not cloned into this repository.

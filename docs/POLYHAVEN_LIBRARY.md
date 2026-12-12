# Full Poly Haven library integration

The workflow can browse and download all three Poly Haven asset families:

- Models: real 3D scene objects and props.
- Textures: PBR maps such as base color, roughness, metallic, normal, displacement, and AO where published.
- HDRIs: image-based environment lighting.

## Why binaries are not committed to Git

The live library contains many large files and multiple resolutions/formats. Committing every binary would make this source repository unnecessarily huge. Instead, the integration queries the complete public catalog and downloads selected assets into assets/polyhaven/.

## Requirements

Python 3.10+; no third-party packages and no API key required. The machine running the script needs network access to api.polyhaven.com and dl.polyhaven.org. The downloader sends a unique User-Agent as required by the API.

## Commands

    python tools/polyhaven_library.py catalog --type all
    python tools/polyhaven_library.py search "road building shop street prop" --type models
    python tools/polyhaven_library.py search "asphalt concrete road" --type textures
    python tools/polyhaven_library.py search "city street daylight" --type hdris

    python tools/polyhaven_library.py download ASSET_ID --type models
    python tools/polyhaven_library.py download ASSET_ID --type textures --quality 2k
    python tools/polyhaven_library.py download ASSET_ID --type hdris --quality 2k

Use the exact asset ID printed by search. Choose 4k for close-up shots and 2k for lighter previews. Files are saved under assets/polyhaven/<type>/<asset_id>/.

## Realism workflow

- Use downloaded model files as actual geometry; a texture or HDRI alone cannot create a road, house, shop, or prop mesh.
- Apply base-color maps in sRGB. Treat roughness, metallic, normal, displacement, and AO maps as non-color data; route normal maps through a Normal Map node.
- Use HDRIs for environment illumination and add key/fill/rim lights where needed.
- Enable contact shadows, ambient occlusion where supported, and reflection-capable materials. Keep roughness physically plausible rather than making every surface glossy.
- Imported models can differ in scale, origin, UVs, and material setup; inspect each asset before final rendering.

## Attribution

When using the live Poly Haven API in this workflow, show **Powered by Poly Haven** in the project/video credits. Poly Haven assets are CC0; the visible credit is a condition of using the live API service.

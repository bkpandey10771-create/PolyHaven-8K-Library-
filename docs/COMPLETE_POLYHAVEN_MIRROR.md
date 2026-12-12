# Complete Poly Haven mirror

This repository now includes tooling to mirror the complete *asset catalog* and download all assets locally.

## Important GitHub storage limitation

The entire Poly Haven binary library is not stored inside this Git repository. The library contains many large files and multiple resolution/format variants; GitHub repositories have practical file and storage limits, and putting a huge asset dump in Git history would make the repo difficult to clone and maintain. The scripts are committed here; downloaded assets live on the machine/storage where the script is run.

Poly Haven publishes three asset families: **models**, **textures**, and **HDRIs**. Its public API exposes catalog metadata, file URLs, sizes, hashes, and dependencies. The assets are CC0. If this project uses the live API, display a visible **Powered by Poly Haven** credit. API requests send a project-specific User-Agent.

## Mirror the complete collection locally

Requires Python 3.10+ and internet access. No API key or third-party Python package is needed.

    python tools/mirror_all_polyhaven.py --output ./polyhaven-mirror

This processes every published model, texture, and HDRI asset. By default it chooses one model file per model, all texture maps at 2K, and one 2K HDRI file per environment. It writes a resumable manifest at polyhaven-mirror/manifest.json.

To test with a small sample first:

    python tools/mirror_all_polyhaven.py --limit 3 --output ./polyhaven-test

To mirror every available file variant and resolution (potentially extremely large):

    python tools/mirror_all_polyhaven.py --all-variants --output ./polyhaven-full-mirror

To mirror only one asset family:

    python tools/mirror_all_polyhaven.py --types models
    python tools/mirror_all_polyhaven.py --types textures --quality 4k
    python tools/mirror_all_polyhaven.py --types hdris --quality 4k

## Sources and terms

- API: https://polyhaven.com/our-api
- Asset license: https://polyhaven.com/license
- API terms: https://github.com/Poly-Haven/Public-API/blob/master/ToS.md

The mirror script skips files that already exist and verifies downloaded files against the API-provided MD5 when available. It records failures in the manifest rather than silently treating them as downloaded.

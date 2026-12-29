# Contributing

Thank you for considering a contribution to Poly Haven 8K Library.

## Before opening an issue

- Search existing issues and pull requests for duplicates.
- For bugs, include the command or API operation, expected result, actual result, Python version, and a minimal reproducible example.
- Remove API keys, tokens, personal paths, and other secrets from logs before sharing them.
- For asset availability questions, include the asset ID and the relevant official API response where possible.

## Development setup

Use Python 3.10 or newer:

```bash
python -m pip install ".[mcp]"
python -m compileall -q src tests blender_scripts cloud
python -m unittest discover -s tests -v
```

The test suite should not require live Poly Haven API access. Add or update mocked unit tests for API behavior and deterministic selection logic.

## Pull request expectations

- Keep changes focused and explain the user-visible problem they solve.
- Add tests for behavior changes and bug fixes.
- Update documentation and examples when commands or behavior change.
- Preserve the official Poly Haven API attribution and descriptive User-Agent requirements.
- Do not commit downloaded binary asset collections, secrets, credentials, or generated files unrelated to the change.
- Do not claim a test passed unless it was actually run.
- Explain any checks that could not be run and why.

## Scope and attribution

This is an independent community project, not an official Poly Haven product. Do not imply endorsement or affiliation. Follow Poly Haven's current API terms when using its API, and retain appropriate source attribution.

By submitting a contribution, you confirm that you have the right to submit it under this repository's MIT license.

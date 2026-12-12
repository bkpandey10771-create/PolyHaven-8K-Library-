# Connect Claude to ZENITH CLOUD Blender

> This guide applies after a real cloud VM is provisioned and the persistent Docker stack is healthy. Creating this file does not start a server.

## 1. Host requirements

- Linux x86_64 VM for the current `cloud/Dockerfile` and installer.
- Docker Engine with the Compose plugin.
- A domain name whose DNS A record points to the VM's public IPv4 address.
- Inbound TCP ports 80 and 443 open in the cloud firewall and host firewall.
- Persistent disk mounted for the deployment directory.
- Enough RAM and disk for the chosen Blender scenes. The current image is CPU-capable; GPU rendering requires separately verified GPU passthrough and drivers.

Do not deploy the current image to ARM64: it downloads the Linux x64 Blender archive.

## 2. Deploy

1. On the VM, clone this repository and enter its root directory.
2. Follow `cloud/PERSISTENT_DEPLOYMENT.md` and `cloud/README.md`.
3. Run the installer as documented. Set the real domain and ACME email when prompted.
4. Keep the generated `.env` private. It contains `BLENDER_MCP_TOKEN`; never paste it into GitHub, chat, screenshots, or a public issue.
5. Wait for Docker Compose to report both services healthy.

## 3. Verify the server before connecting Claude

From a browser, open `https://YOUR_DOMAIN/health`. It should return JSON with `status` equal to `ok`, `blender_executable_available` true, and `workspace_writable` true.

The MCP endpoint is `https://YOUR_DOMAIN/mcp` and uses Streamable HTTP. The request header is:

```http
Authorization: Bearer YOUR_BLENDER_MCP_TOKEN
```

Do not test by opening `/mcp` as a normal webpage; it is an MCP transport endpoint, not a website.

## 4. Add it in Claude

1. Open Claude settings and find **Connectors** (or **Integrations**, depending on the client/version).
2. Choose **Add custom connector** / **Add MCP server**.
3. Enter a name such as `ZENITH CLOUD Blender`.
4. Set the server URL to `https://YOUR_DOMAIN/mcp`.
5. Choose the remote **HTTP / Streamable HTTP** transport if asked.
6. Add the HTTP header `Authorization` with value `Bearer YOUR_BLENDER_MCP_TOKEN`.
7. Save, then complete Claude's connection/authorization prompt.
8. Confirm the connector shows connected and its tools are available.

Claude's connector UI and supported authentication fields can vary by plan and client. If the client does not offer custom remote MCP connectors, this exact URL cannot be added there; use a Claude client that supports remote MCP.

## 4A. Available Poly Haven tools

The same connector exposes Poly Haven tools alongside Blender tools:
- `polyhaven_list_assets` — page through all public catalogue entries with `asset_type=all|hdris|textures|models`, `offset`, and `limit`.
- `polyhaven_search_assets`, `polyhaven_inspect_asset`, `polyhaven_find_similar_assets`.
- `polyhaven_download_asset` — download an asset into the cloud workspace.
- `polyhaven_bulk_download_assets` — for a full public mirror, use `asset_type=all`, `all_variants=true`, and `confirm_large_download=true`. This can take substantial time and storage; check the returned manifest and retry failed assets.
- `polyhaven_asset_taxonomy`, `polyhaven_category_counts`.

Ask Claude to call `polyhaven_list_assets` repeatedly using each returned `next_offset` until it is null. Then inspect representative assets with `all_variants=true`. A full bulk run is complete only when the manifest reports no failed assets and the expected catalogue has been processed.

This is full access to the live public API catalogue and its publicly exposed files, not a bypass for key-gated early-access assets, private/staging assets, or unavailable source files.

## 5. First safe test

Ask Claude to call `get_blender_capabilities`, then `inspect_blender_scene`. Next ask it to create a cube, move it to X=2, save the project, and report the result. Finally ask for a low-resolution still render. Confirm the `.blend` and render appear in the persistent workspace.

Do not start with arbitrary scripts from untrusted sources. The `execute_blender_python` tool can run powerful Python code inside the Blender container; anyone holding the bearer token can use that power.

## 6. What this does and does not guarantee

- Docker restart policies and the watchdog help recover from process/container failures.
- Persistent storage keeps project files across container restarts, but it is not a substitute for off-host backups.
- A VM, domain, DNS, TLS certificate, provider account, and provider capacity are still required.
- This setup does not guarantee one year of uninterrupted uptime. Provider outages, free-tier reclamation, account holds, quota changes, and maintenance can interrupt service.
- Never enable paid resources or automatic billing unless the account owner explicitly approves the spending limit.

## Troubleshooting

| Symptom | Check |
|---|---|
| `/health` is unreachable | VM state, DNS A record, firewall ports 80/443, Caddy logs |
| `/health` says degraded | Blender executable path and writable persistent workspace |
| Claude gets 401 | Exact `Authorization: Bearer ...` header and current `.env` token |
| Claude cannot initialize MCP | URL ends in `/mcp`; use Streamable HTTP; inspect `blender-mcp` logs |
| Blender tools fail | Container logs, available RAM/disk, Blender process exit code |
| Files disappear after restart | Confirm `./persistent-data:/data` mount and backup job status |
# Persistent Blender MCP server (VPS deployment)

This is the persistent alternative to the temporary Colab + Quick Tunnel notebook. It runs Blender 5.2.5 LTS and the authenticated Streamable HTTP MCP server in Docker, with automatic container restart and persistent project storage.

## Important truth about uptime

A stable MCP URL does not itself guarantee uninterrupted service. The VPS must remain powered on, its provider/network must remain available, and its storage must not fill. Docker restarts the service after process/container failure and Caddy renews HTTPS certificates. A VPS is normally a paid service; do not assume an always-free VM or GPU is available. This deployment does not silently create or purchase a cloud account.

## Requirements

- An always-on Linux VPS (Ubuntu 22.04/24.04 recommended), x86_64, with Docker Engine and Docker Compose plugin.
- A domain or subdomain with an A record pointing to the VPS IPv4 address.
- Inbound TCP ports 80 and 443 allowed in the VPS firewall/security group.
- Enough disk space for Blender, downloaded assets, .blend files and renders. Keep backups.
- CPU works; NVIDIA GPU requires a separately provisioned compatible GPU VPS and driver/runtime setup.

## Deploy

1. Clone this repository on the VPS.
2. Copy .env.example to .env.
3. Set MCP_DOMAIN and ACME_EMAIL to your real domain/email.
4. Generate a secret using 'openssl rand -hex 32' and put it in BLENDER_MCP_TOKEN. Never paste it into GitHub or a public chat.
5. Ensure the domain DNS A record points to this VPS and ports 80/443 are open.
6. Run:
   ```bash
   docker compose up -d --build
   docker compose ps
   docker compose logs -f blender-mcp caddy
   ```
7. Health check: https://YOUR_DOMAIN/health
8. Configure Claude's remote MCP connector with URL https://YOUR_DOMAIN/mcp and header Authorization: Bearer YOUR_TOKEN.

## Persistence and recovery

- Docker uses restart: unless-stopped; it restarts the MCP process after crashes and starts containers again after host reboot when Docker is enabled.
- Caddy terminates HTTPS and proxies to the private MCP container; port 8000 is not published to the internet.
- ./persistent-data is mounted into /data; Blender workspace is /data/workspace and survives container replacement/rebuilds.
- Check status with 'docker compose ps'; logs with 'docker compose logs --tail=200 blender-mcp'.
- Update with 'git pull && docker compose up -d --build'. Back up persistent-data before upgrades.
- If the VPS itself is unreachable, no software inside it can keep the connection alive. Claude may need to reconnect after an outage; the URL and token remain unchanged.

## Security

- Keep .env private. The bearer token grants powerful arbitrary Python execution in Blender.
- Do not expose port 8000 publicly. Only ports 80/443 are published by Caddy.
- Use a long unique token, restrict VPS SSH access, patch the OS and back up project data.
- Do not put Poly Haven API keys or third-party credentials into source control.

## Limits

- This keeps the server available independently of the Android phone and Claude chat being open.
- It does not guarantee zero downtime, free GPU, unlimited rendering, or a GUI desktop. A browser desktop is a separate optional service and increases attack surface.
- The Colab notebook remains a temporary test/demo path. Do not use its temporary trycloudflare.com URL for a permanent Claude connector.

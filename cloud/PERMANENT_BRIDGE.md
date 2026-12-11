# Cloud Blender Permanent Bridge

This adds a self-healing service layer to the authenticated Blender MCP deployment. It is designed for administration from an Android browser-based terminal; no local PC or laptop is needed.

## Added features

- cloud/install-permanent.sh: guided first-time setup on Ubuntu 22.04/24.04 x86_64.
- blender-stack.service: starts Docker Compose at boot.
- blender-health-watchdog.timer: checks Blender MCP and Caddy every minute and restarts failed components.
- blender-backup.timer: daily workspace backups, retaining the latest seven archives.
- Existing Docker restart policies, authenticated MCP, Caddy HTTPS and persistent workspace remain in use.

## Honest uptime limits

A GitHub repository cannot supply always-on CPU, RAM, disk, public IP or GPU. This package does not create or pay for a VM. The owner must supply an always-on cloud VM and a stable hostname whose DNS points to that VM. A stopped/failed VM, provider outage, broken DNS, expired account, full disk or network outage can still interrupt access. The watchdog repairs software failures on a reachable host, not provider failures. Zero downtime is not promised.

The current Dockerfile downloads the official Linux x86_64 Blender build. The installer rejects ARM hosts rather than silently deploying an incompatible binary. GPU rendering still requires a compatible GPU VM, drivers and container runtime.

## Android-first deployment

1. Create/use an Ubuntu 22.04/24.04 x86_64 cloud VM with Docker Engine and Compose plugin. Allow inbound TCP 80 and 443.
2. In the provider's browser-based terminal, clone this repository into /opt/cloud-blender.
3. Point a DNS A record for a hostname you control to the VM public IPv4.
4. Run: sudo bash cloud/install-permanent.sh
5. The script creates a private .env with a random 256-bit bearer token if one does not exist. It does not print the token.
6. Check: systemctl status blender-stack
7. Open https://YOUR_HOSTNAME/health.
8. Add a Claude remote MCP connector at https://YOUR_HOSTNAME/mcp with header Authorization: Bearer YOUR_TOKEN. Read the token privately from .env; never send it to ChatGPT or commit it to GitHub.

## Domain-free stable URL option (Tailscale Funnel)

If you do not own a domain, use the separate Tailscale deployment instead of the Caddy/domain steps above:

1. Follow [TAILSCALE_FUNNEL.md](TAILSCALE_FUNNEL.md).
2. Use `docker-compose.tailscale.yml` and `sudo bash cloud/install-tailscale-funnel.sh`.
3. Tailscale provides a stable `https://<machine>.<tailnet>.ts.net/mcp` address; no custom domain or inbound firewall ports are needed.
4. Claude still needs the private bearer token from `.env`.

This still requires an always-on cloud VM. Tailscale Funnel is a tunnel, not compute. See the official [Tailscale Funnel documentation](https://tailscale.com/docs/features/tailscale-funnel).

## Operations

- Status: cd /opt/cloud-blender && docker compose ps
- Logs: cd /opt/cloud-blender && docker compose logs --tail=200 blender-mcp caddy
- Watchdog: systemctl status blender-health-watchdog.timer
- Backups: ls -lh /opt/cloud-blender/persistent-data/backups
- Restart: sudo systemctl restart blender-stack
- Update: back up workspace, git pull, then sudo systemctl restart blender-stack

## Security

The MCP bearer token authorizes powerful arbitrary Python execution inside Blender. Keep .env private, restrict VM SSH access, patch the VM and do not expose port 8000 publicly. Backup archives intentionally exclude .env and credentials.

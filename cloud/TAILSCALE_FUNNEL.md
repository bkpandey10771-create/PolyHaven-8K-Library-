# Cloud Blender with a stable Tailscale Funnel URL

This deployment removes the need to buy a domain or configure DNS. Tailscale Funnel publishes the host's local Blender MCP service at a stable HTTPS name under `*.ts.net`. Claude does not need to join the Tailscale network.

## What this solves

- Stable HTTPS hostname on the Tailscale device (not a random Quick Tunnel URL).
- No custom domain or inbound firewall ports required.
- Funnel configuration is stored by the Tailscale daemon and restored when the daemon starts.
- Blender runs in Docker with restart policy and persistent workspace storage.
- systemd starts the Docker stack and Funnel after host reboot.
- Watchdog checks the Blender MCP health endpoint; daily backups retain seven archives.

## What it does not solve

A cloud VM is still required. Tailscale Funnel is a network tunnel, not a computer or a free compute service. If the VM is stopped or the provider/network is down, Claude cannot reach Blender. CPU-only hosts do not provide GPU rendering. This image currently requires an x86_64 Linux VM.

## Android-first setup

1. Create an Ubuntu 22.04/24.04 x86_64 VM with a provider that offers a browser-based console/terminal.
2. Install Docker Engine and Docker Compose on the VM.
3. In the Tailscale admin console, create an auth key. Prefer a short-lived, one-off key; do not paste it into ChatGPT or GitHub.
4. Ensure Funnel is allowed in the tailnet policy and HTTPS/MagicDNS are enabled. Official guide: https://tailscale.com/docs/features/tailscale-funnel
5. Clone this repository into `/opt/cloud-blender` using the provider's browser terminal.
6. Run `sudo bash cloud/install-tailscale-funnel.sh`. Paste the auth key only into the VM terminal; input is hidden.
7. The installer prints a stable `https://<machine>.<tailnet>.ts.net/mcp` URL. It creates a private `.env` token and never prints it.
8. Read `BLENDER_MCP_TOKEN` privately on the VM, then add a Claude remote MCP connector with that URL and header `Authorization: Bearer <token>`.

## Verify

- `systemctl status blender-stack blender-tailscale-funnel`
- `tailscale funnel status`
- `docker compose -f docker-compose.tailscale.yml ps`
- Open `https://<machine>.<tailnet>.ts.net/health`; expect JSON with `"status":"ok"`.
- Claude MCP endpoint: `https://<machine>.<tailnet>.ts.net/mcp`.

## Security

Funnel makes the HTTPS endpoint reachable from the public internet. The Blender MCP server requires a random 256-bit bearer token on every `/mcp` request. Keep the token private, keep port 8000 bound to localhost, and never commit `.env`. The health endpoint reveals only liveness information and no secrets.

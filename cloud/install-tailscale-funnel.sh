#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[[ "$ROOT" == "/opt/cloud-blender" ]] || { echo "Clone the repository into /opt/cloud-blender first." >&2; exit 1; }
[[ "$(uname -m)" == "x86_64" ]] || { echo "This Blender image currently requires x86_64; host is $(uname -m)." >&2; exit 1; }
[[ $EUID -eq 0 ]] || { echo "Run with: sudo bash cloud/install-tailscale-funnel.sh"; exit 1; }
[[ -f docker-compose.tailscale.yml && -f cloud/Dockerfile ]] || { echo "Run from the repository root."; exit 1; }
command -v docker >/dev/null || { echo "Docker Engine is required."; exit 1; }
docker compose version >/dev/null
command -v openssl >/dev/null
if ! command -v tailscale >/dev/null; then
  echo "Installing Tailscale from its official Linux installer..."
  curl -fsSL https://tailscale.com/install.sh | sh
fi
systemctl enable --now docker tailscaled
if ! tailscale status >/dev/null 2>&1; then
  echo "Create a Tailscale auth key in the Tailscale admin console."
  read -r -s -p "Paste the auth key here (input is hidden): " TS_AUTHKEY
  echo
  [[ -n "$TS_AUTHKEY" ]] || { echo "No auth key supplied."; exit 1; }
  tailscale up --auth-key="$TS_AUTHKEY" --hostname=cloud-blender --accept-dns=false
  unset TS_AUTHKEY
fi
if [[ ! -f .env ]]; then
  TOKEN="$(openssl rand -hex 32)"
  umask 077
  printf 'BLENDER_MCP_TOKEN=%s\n' "$TOKEN" > .env
  chmod 600 .env
  unset TOKEN
else
  if ! grep -Eq '^BLENDER_MCP_TOKEN=.{32,}$' .env; then
    echo "Existing .env has no valid BLENDER_MCP_TOKEN; refusing to overwrite it." >&2
    exit 1
  fi
  chmod 600 .env
fi
mkdir -p persistent-data/workspace persistent-data/backups
chmod 700 persistent-data
docker compose -f docker-compose.tailscale.yml up -d --build
install -D -m 0644 cloud/systemd/blender-stack.service /etc/systemd/system/blender-stack.service
# Use the same systemd stack lifecycle with the Tailscale-specific compose file.
cat > /etc/systemd/system/blender-stack.service <<'UNIT'
[Unit]
Description=Cloud Blender MCP stack (Tailscale Funnel)
Requires=docker.service
After=docker.service network-online.target
Wants=network-online.target

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/cloud-blender
ExecStart=/usr/bin/docker compose -f docker-compose.tailscale.yml up -d --build
ExecReload=/usr/bin/docker compose -f docker-compose.tailscale.yml up -d --build
ExecStop=/usr/bin/docker compose -f docker-compose.tailscale.yml down
TimeoutStartSec=0
TimeoutStopSec=120

[Install]
WantedBy=multi-user.target
UNIT
install -D -m 0644 cloud/systemd/blender-tailscale-funnel.service /etc/systemd/system/blender-tailscale-funnel.service
systemctl daemon-reload
systemctl enable --now blender-stack.service
systemctl enable --now blender-tailscale-funnel.service
install -D -m 0755 cloud/systemd/blender-health-watchdog-tailscale.sh /usr/local/sbin/blender-health-watchdog
install -D -m 0644 cloud/systemd/blender-health-watchdog.service /etc/systemd/system/blender-health-watchdog.service
install -D -m 0644 cloud/systemd/blender-health-watchdog.timer /etc/systemd/system/blender-health-watchdog.timer
install -D -m 0755 cloud/systemd/blender-backup.sh /usr/local/sbin/blender-backup
install -D -m 0644 cloud/systemd/blender-backup.service /etc/systemd/system/blender-backup.service
install -D -m 0644 cloud/systemd/blender-backup.timer /etc/systemd/system/blender-backup.timer
systemctl enable --now blender-health-watchdog.timer blender-backup.timer
HOST="$(tailscale status --json | python3 -c 'import json,sys; print(json.load(sys.stdin).get("Self",{}).get("DNSName","").rstrip("."))')"
if [[ -z "$HOST" ]]; then
  echo "Could not read the Tailscale DNS name. Run: tailscale status"
  exit 1
fi
echo
echo "Stable Tailscale Funnel URL: https://$HOST"
echo "Health check: https://$HOST/health"
echo "Claude MCP URL: https://$HOST/mcp"
echo "Claude authorization header: Bearer <BLENDER_MCP_TOKEN from private .env>"
echo "Token is not displayed. Never paste .env into chat or commit it."
echo "Funnel is public HTTPS; the MCP bearer token remains mandatory."

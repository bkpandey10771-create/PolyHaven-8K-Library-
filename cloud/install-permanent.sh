#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
if [[ "$ROOT" != "/opt/cloud-blender" ]]; then echo "Clone the repository into /opt/cloud-blender before running this installer." >&2; exit 1; fi
if [[ "$(uname -m)" != "x86_64" ]]; then echo "ERROR: This image downloads x86_64 Blender; host is $(uname -m)." >&2; exit 1; fi
if [[ ! -f docker-compose.yml || ! -f cloud/Dockerfile ]]; then echo "Run from a checked-out project." >&2; exit 1; fi
if [[ $EUID -ne 0 ]]; then echo "Run with: sudo bash cloud/install-permanent.sh" >&2; exit 1; fi
command -v docker >/dev/null || { echo "Docker Engine is missing."; exit 1; }
docker compose version >/dev/null
command -v openssl >/dev/null
read -r -p "Permanent hostname (e.g. blender.example.com): " MCP_DOMAIN
read -r -p "Email for HTTPS certificate notices: " ACME_EMAIL
[[ "$MCP_DOMAIN" == *.* && "$MCP_DOMAIN" != *" "* ]] || { echo "Enter a valid hostname."; exit 1; }
[[ "$ACME_EMAIL" == *@*.* ]] || { echo "Enter a valid email."; exit 1; }
if [[ -f .env ]]; then
  grep -Eq '^BLENDER_MCP_TOKEN=.{32,} || { echo "Existing .env has no valid token; refusing to overwrite it."; exit 1; }
  grep -q '^MCP_DOMAIN=' .env || { echo "Existing .env is missing MCP_DOMAIN."; exit 1; }
  echo "Existing .env found; preserving secrets and settings."
else
  TOKEN="$(openssl rand -hex 32)"
  umask 077
  printf 'MCP_DOMAIN=%s\nACME_EMAIL=%s\nBLENDER_MCP_TOKEN=%s\n' "$MCP_DOMAIN" "$ACME_EMAIL" "$TOKEN" > .env
  chmod 600 .env
  echo "Created private .env and generated a 256-bit token (not displayed)."
fi
mkdir -p persistent-data/workspace persistent-data/backups
chmod 700 persistent-data
install -D -m 0644 cloud/systemd/blender-stack.service /etc/systemd/system/blender-stack.service
install -D -m 0755 cloud/systemd/blender-health-watchdog.sh /usr/local/sbin/blender-health-watchdog
install -D -m 0644 cloud/systemd/blender-health-watchdog.service /etc/systemd/system/blender-health-watchdog.service
install -D -m 0644 cloud/systemd/blender-health-watchdog.timer /etc/systemd/system/blender-health-watchdog.timer
install -D -m 0755 cloud/systemd/blender-backup.sh /usr/local/sbin/blender-backup
install -D -m 0644 cloud/systemd/blender-backup.service /etc/systemd/system/blender-backup.service
install -D -m 0644 cloud/systemd/blender-backup.timer /etc/systemd/system/blender-backup.timer
systemctl daemon-reload
systemctl enable --now docker blender-stack.service blender-health-watchdog.timer blender-backup.timer
echo
echo "Stack started. Status: systemctl status blender-stack"
echo "Health: https://$MCP_DOMAIN/health"
echo "Claude MCP URL: https://$MCP_DOMAIN/mcp"
echo "Claude header: Authorization: Bearer <private BLENDER_MCP_TOKEN from .env>"
echo "DNS must point $MCP_DOMAIN to this VM; allow inbound TCP 80 and 443."
echo "Never paste .env or its token into chat or GitHub."
 .env || { echo "Existing .env has no valid token; refusing to overwrite it."; exit 1; }
  grep -q '^MCP_DOMAIN=' .env || { echo "Existing .env is missing MCP_DOMAIN."; exit 1; }
  echo "Existing .env found; preserving secrets and settings."
else
  TOKEN="$(openssl rand -hex 32)"
  umask 077
  printf 'MCP_DOMAIN=%s\nACME_EMAIL=%s\nBLENDER_MCP_TOKEN=%s\n' "$MCP_DOMAIN" "$ACME_EMAIL" "$TOKEN" > .env
  chmod 600 .env
  echo "Created private .env and generated a 256-bit token (not displayed)."
fi
mkdir -p persistent-data/workspace persistent-data/backups
chmod 700 persistent-data
install -D -m 0644 cloud/systemd/blender-stack.service /etc/systemd/system/blender-stack.service
install -D -m 0755 cloud/systemd/blender-health-watchdog.sh /usr/local/sbin/blender-health-watchdog
install -D -m 0644 cloud/systemd/blender-health-watchdog.service /etc/systemd/system/blender-health-watchdog.service
install -D -m 0644 cloud/systemd/blender-health-watchdog.timer /etc/systemd/system/blender-health-watchdog.timer
install -D -m 0755 cloud/systemd/blender-backup.sh /usr/local/sbin/blender-backup
install -D -m 0644 cloud/systemd/blender-backup.service /etc/systemd/system/blender-backup.service
install -D -m 0644 cloud/systemd/blender-backup.timer /etc/systemd/system/blender-backup.timer
systemctl daemon-reload
systemctl enable --now docker blender-stack.service blender-health-watchdog.timer blender-backup.timer
echo
echo "Stack started. Status: systemctl status blender-stack"
echo "Health: https://$MCP_DOMAIN/health"
echo "Claude MCP URL: https://$MCP_DOMAIN/mcp"
echo "Claude header: Authorization: Bearer <private BLENDER_MCP_TOKEN from .env>"
echo "DNS must point $MCP_DOMAIN to this VM; allow inbound TCP 80 and 443."
echo "Never paste .env or its token into chat or GitHub."

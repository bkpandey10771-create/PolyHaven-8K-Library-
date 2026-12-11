#!/usr/bin/env bash
set -u
ROOT=/opt/cloud-blender
cd "$ROOT" || exit 1
if ! /usr/bin/docker compose ps --status running --services | grep -qx blender-mcp; then
  logger -t blender-watchdog "Blender MCP container is not running; restarting stack"
  /usr/bin/docker compose up -d blender-mcp caddy || exit 1
fi
if ! /usr/bin/docker compose exec -T blender-mcp python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=8).read()" >/dev/null 2>&1; then
  logger -t blender-watchdog "Blender MCP health check failed; restarting service"
  /usr/bin/docker compose restart blender-mcp
fi
if ! /usr/bin/docker compose ps --status running --services | grep -qx caddy; then
  logger -t blender-watchdog "Caddy is not running; restarting proxy"
  /usr/bin/docker compose up -d caddy
fi

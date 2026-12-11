#!/usr/bin/env bash
set -u
ROOT=/opt/cloud-blender
cd "$ROOT" || exit 1
compose=(/usr/bin/docker compose -f docker-compose.tailscale.yml)
if ! "${compose[@]}" ps --status running --services | grep -qx blender-mcp; then
  logger -t blender-watchdog "Blender MCP container is not running; restarting Tailscale stack"
  "${compose[@]}" up -d blender-mcp || exit 1
fi
if ! "${compose[@]}" exec -T blender-mcp python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=8).read()" >/dev/null 2>&1; then
  logger -t blender-watchdog "Blender MCP health check failed; restarting service"
  "${compose[@]}" restart blender-mcp
fi
if ! /usr/bin/tailscale status >/dev/null 2>&1; then
  logger -t blender-watchdog "Tailscale daemon is not ready; Funnel will recover when it reconnects"
fi

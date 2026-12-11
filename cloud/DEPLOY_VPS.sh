#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env from .env.example. Edit MCP_DOMAIN, ACME_EMAIL and BLENDER_MCP_TOKEN, then rerun."
  exit 2
fi
if grep -q 'replace-with-a-random-secret' .env; then
  echo "Set a unique BLENDER_MCP_TOKEN in .env before deployment." >&2
  exit 2
fi
docker compose up -d --build
docker compose ps

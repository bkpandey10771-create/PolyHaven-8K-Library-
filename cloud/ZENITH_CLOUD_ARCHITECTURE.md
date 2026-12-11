# ZENITH CLOUD — scalable Blender control architecture

> Status: architecture and implementation plan, not a deployed cloud service.
> This document does not provision compute, create a cloud account, or promise free unlimited capacity.

## Non-negotiable reality

No software can create unlimited CPU, RAM, GPU, storage, bandwidth, or electricity for free. A permanent URL is also not the same as permanent compute. Every host has quotas, capacity limits, maintenance windows, and failure modes. This project must never label a bounded free tier as unlimited or zero-error.

The achievable goal is an elastic, provider-neutral control plane that keeps a stable MCP gateway URL where a host is available; queues jobs when no worker capacity is available; starts workers only within explicitly configured budgets; retries recoverable failures with bounded backoff and idempotency; checkpoints Blender projects and render outputs to durable storage; resumes queued work when a worker returns; and reports capacity, quota, storage, and provider outages honestly.

## Proposed components

1. **MCP gateway** — authenticated HTTPS endpoint; validates requests, applies limits, and submits jobs. Never expose arbitrary Python execution without strong authentication.
2. **Job broker** — durable queue with job IDs and queued/running/succeeded/failed/cancelled states, retry count, deadlines, and idempotency keys.
3. **Worker adapters** — provider-specific CPU/GPU workers. A worker advertises architecture, Blender version, RAM, GPU and available disk before accepting a job.
4. **Blender worker image** — pinned Blender build and dependencies. Current cloud/Dockerfile downloads the x86_64 Blender archive and is not compatible with ARM hosts as written.
5. **Artifact store** — persistent project files, logs, manifests and render outputs. Apply storage quotas, lifecycle rules, checksums and backups.
6. **Scheduler** — dispatches only when a compatible worker and budget are available. Free-tier exhaustion leaves work queued; it must not silently create paid resources.
7. **Health and recovery** — readiness/liveness checks, watchdog, bounded restarts, alerting, and recovery documentation. A watchdog cannot repair a provider outage or failed physical host.

## Capacity and cost policy

- Default mode: free-only, no paid resources, no automatic billing upgrade.
- Enforce hard monthly CPU-hour, RAM-hour, storage, bandwidth and GPU budgets supplied by the user/provider.
- When a quota is exhausted, pause dispatch and keep jobs queued; do not spin up paid capacity.
- Optional burst mode must remain disabled unless the user explicitly authorizes a spending limit.
- Show actual capacity and quota remaining; never describe this as unlimited.
- A free host may sleep, reclaim idle instances, change quotas, or become unavailable. The gateway itself needs a continuously available host to provide a continuously reachable URL.

## Reliability policy

- Use bounded exponential retry with jitter for transient worker/network errors.
- Do not automatically retry non-idempotent operations unless their job ID/checkpoint makes retry safe.
- Save checkpoints before expensive render stages and atomically publish completed artifacts.
- Keep structured logs and a health endpoint; redact bearer tokens and credentials.
- Back up project data separately from the worker VM.
- Surface permanent errors to the user with a clear reason instead of retrying forever.

## Blender compatibility gate

Before deploying any worker, run architecture check (x86_64 or aarch64), Blender executable/version check, background startup and bpy smoke test, small scene create/save/render test, output integrity and workspace persistence test, and MCP authentication/health-check test.

The current persistent installer and Dockerfile target x86_64. Do not deploy them to an ARM VM without a separately verified ARM64 Blender build and matching container image. A community build is not equivalent to an official supported release.

## Current repository status

- Existing remote MCP server and Blender control tools are in cloud/blender_mcp_server.py.
- Existing persistent Docker/Caddy deployment is documented in cloud/PERSISTENT_DEPLOYMENT.md.
- Existing installer cloud/install-permanent.sh requires an x86_64 host, Docker Compose, a real domain and public ports 80/443.
- No cloud VM, domain, public MCP URL, or live Claude connection is provisioned by this repository commit.
- The Colab notebook is a temporary session and must not be represented as permanent hosting.

## Safe implementation order

1. Keep the current x86_64 persistent deployment as a manually provisioned option.
2. Add a durable job queue and artifact manifest before adding more worker providers.
3. Add provider adapters one at a time, starting with a verified CPU worker.
4. Add GPU workers only after confirming driver/runtime compatibility and an explicit budget.
5. Run integration tests on the actual target architecture before advertising support.
6. Publish uptime/capacity as measured service indicators, never as guarantees.

## User-facing promise

ZENITH CLOUD can aim for a stable endpoint, resumable jobs, durable files, bounded retries and transparent resource accounting. It cannot promise unlimited free compute, uninterrupted 24/7 uptime, or that errors will never occur.
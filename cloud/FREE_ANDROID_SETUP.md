# Free Android setup: Blender + Claude remote MCP

This is the no-card, no-paid-plan test path. It uses a temporary Google Colab runtime; it is not a permanent server and cannot promise 24/7 uptime.

## Open the notebook

Open the existing notebook directly in Colab:

https://colab.research.google.com/github/bkpandey10771-create/PolyHaven-8K-Library-/blob/main/notebooks/colab_blender_remote_mcp.ipynb

## Run it from Android

1. Sign in to Colab with a Google account. No cloud VM purchase or payment card is needed for the standard free runtime.
2. Open the notebook link above. If the page is cramped, enable Chrome's **Desktop site**.
3. In Colab, choose **Runtime → Run all** (or run each cell from top to bottom).
4. When asked, approve the Google Drive mount. The notebook saves projects, renders, and downloaded assets in `MyDrive/ZENITH-Blender/workspace`.
5. Wait until the tunnel cell prints `CLAUDE REMOTE MCP URL` and `AUTHORIZATION HEADER`.
6. In Claude, add a custom remote MCP connector if your Claude plan/client supports it. Use the printed URL and the full Authorization header exactly as shown.
7. Keep the Colab runtime running while Claude uses Blender. If the runtime ends, rerun the notebook and add the new URL/token to Claude.

## Security

- The Authorization value is a secret that grants powerful Blender Python execution. Do not post it in GitHub, screenshots, public chats, or support forums.
- Do not share notebook output with anyone. If the token is exposed, stop the runtime and rerun the notebook to generate a new token.
- Google Drive stores workspace files; it does not host the running Blender process.

## What this free path can and cannot do

- Blender runs in Google's temporary Colab VM, not on the Android phone.
- Google Drive keeps saved workspace files across runtime resets, subject to Drive storage and sync limitations.
- Colab can disconnect, reclaim, or limit a free session. The tunnel URL changes when restarted.
- Free GPU availability is not guaranteed. CPU rendering is the fallback and may be slow.
- This is a temporary connection test, not a dedicated 24/7 server. No unlimited compute or one-year uptime is promised.
- Poly Haven assets are downloaded on demand from its API; the repository does not bundle every original asset.

## First test in Claude

Ask Claude to:

1. Call `get_blender_capabilities`.
2. Call `inspect_blender_scene`.
3. Create a cube at X=2, save the project, and report the saved workspace path.
4. Render a small still at 25% resolution using CPU.

If any step fails, check the Colab cell output and `/content/blender-mcp.log`. Never paste the bearer token into a public issue.

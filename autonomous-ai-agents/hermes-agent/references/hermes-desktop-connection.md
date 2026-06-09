# Connecting Hermes Desktop (Electron GUI) to Hermes Agent via API Server

> Community desktop client: [fathah/hermes-desktop](https://github.com/fathah/hermes-desktop) (⭐8.8k, Electron + TypeScript + Vite)
> Community web UI: [nesquena/hermes-webui](https://github.com/nesquena/hermes-webui) (⭐9.6k, Python + vanilla JS)

## Architecture

```
┌──────────────────────────────┐       HTTP/OpenAI API        ┌──────────────────────┐
│  Windows / macOS / Linux     │  ──────────────────────────→  │  Hermes Agent (WSL)   │
│  Hermes Desktop (Electron)   │  ←──────────────────────────  │  API Server :8642     │
│                              │       SSE streaming           │                      │
└──────────────────────────────┘                               └──────────────────────┘
```

hermes-desktop connects to Hermes Agent via the **API Server platform** (`gateway/platforms/api_server.py`), which exposes an OpenAI-compatible HTTP API on port 8642 by default.

## Connection Modes

| Mode | Config method | Features | Best for |
|------|--------------|----------|----------|
| **Remote** | HTTP URL + API key | Chat only | Quick setup, cross-machine |
| **SSH Tunnel** | SSH to host | Full: sessions, skills, memory, profiles, tools, gateway, logs, cron | Full management parity |

## Setup Steps

### 1. Enable the API Server

Add to `~/.hermes/.env`:

```bash
API_SERVER_KEY=RfPlatine                      # any secret you choose
API_SERVER_HOST=0.0.0.0                       # bind all interfaces (needed for WSL→Windows)
API_SERVER_PORT=8642                          # default port
```

### 2. Start the Gateway

```bash
hermes gateway run
```

The API server auto-activates when `API_SERVER_KEY` is set. Verify it's running:

```bash
curl http://127.0.0.1:8642/health
# → {"status": "ok", "platform": "hermes-agent"}
```

### 3. Find the Reachable Address

**If Hermes is in WSL2 and desktop is on Windows:**

WSL2 has its own virtual network. The WSL gateway IP (`ip route` → `172.26.32.1`) is the **Windows host's address** as seen from WSL — NOT the address Windows uses to reach WSL.

To find the correct WSL instance IP:

```bash
hostname -I | awk '{print $1}'
# → 172.26.32.219  (example — varies per instance)
```

Use this IP in the desktop client, NOT the gateway IP.

**If both Hermes and desktop are on the same native Linux/macOS:** use `http://127.0.0.1:8642`.

**If Hermes is on a remote VPS:** use the VPS public IP and ensure port 8642 is open in the firewall.

### 4. Configure Hermes Desktop

Open hermes-desktop → select **Remote** connection mode:

| Field | Value |
|-------|-------|
| URL | `http://172.26.32.219:8642` (or your WSL/remote IP) |
| API Key | `RfPlatine` (or whatever you set in `.env`) |

Click connect. The desktop should show the chat interface, using the same Hermes Agent model/config as the CLI.

## API Server Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Health check |
| `/v1/chat/completions` | POST | OpenAI Chat Completions (stateless) |
| `/v1/responses` | POST | OpenAI Responses API (stateful) |
| `/v1/models` | GET | Lists available models |
| `/v1/runs` | POST | Start a run (returns run_id) |
| `/v1/runs/{id}/events` | GET | SSE stream of lifecycle events |
| `/v1/runs/{id}/stop` | POST | Interrupt a running agent |

## Pitfalls

- **WSL2 IP confusion**: `ip route show default | grep via` returns the **Windows host's** IP on the WSL virtual switch. The **WSL instance's** IP is found via `hostname -I`. These are different addresses.
- **Port conflict**: If port 8642 is already in use, the gateway logs an error and refuses to start. Change via `API_SERVER_PORT`.
- **Authentication required when exposed**: If `API_SERVER_HOST` is set to `0.0.0.0` (or any non-localhost address), the API server **requires** a real API key (min 8 chars) and refuses to start without one.
- **Gateway must be running**: The API server is part of `hermes gateway run` — it does not run standalone. The CLI session (`hermes` alone) does not start it.
- **SSH Tunnel mode gives full parity**: Remote mode only proxies chat. For sessions, skills, memory, profiles, cron — use SSH Tunnel mode so all screens read `~/.hermes/` from the remote host.

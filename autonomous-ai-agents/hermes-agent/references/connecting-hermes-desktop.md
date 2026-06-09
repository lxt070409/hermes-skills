# Connecting Community Desktop/Web Clients to WSL Hermes

Guide for connecting a community frontend (hermes-desktop, hermes-webui, etc.)
running on **Windows** to a Hermes Agent instance running inside **WSL2**.

## Architecture Overview

```
┌──────────────────────────────────────────────────────┐
│  Windows Host                                         │
│  ┌────────────────┐     ┌─────────────────────────┐  │
│  │ hermes-desktop  │────→│ WSL2 (172.x.x.1)        │  │
│  │ (Electron GUI)  │     │ ┌─────────────────┐    │  │
│  │ Remote/SSH mode │     │ │ Hermes API Svr  │    │  │
│  └────────────────┘     │ │ :8642            │    │  │
│                          │ └─────────────────┘    │  │
│                          └─────────────────────────┘  │
└──────────────────────────────────────────────────────┘
```

## Prerequisites

- Hermes installed in WSL (`~/.hermes/`)
- hermes-desktop (or other frontend) installed on Windows
- WSL2 (not WSL1)

## Option A: Remote Mode (API Server) — Recommended for Chat

Uses Hermes's built-in API Server platform adapter — an OpenAI-compatible HTTP API.

### Step 1: Configure API Server in WSL

```bash
# Set host to 0.0.0.0 so Windows can reach it (WSL2 needs this)
hermes config set platforms.api_server.host "0.0.0.0"
hermes config set platforms.api_server.port 8642

# Set a real API key (required when binding to 0.0.0.0)
hermes config set platforms.api_server.key "$(openssl rand -hex 32)"

# Or via env var:
export API_SERVER_KEY="your-secret-key"
```

### Step 2: Start the Gateway

```bash
hermes gateway run
```

The API server starts on **0.0.0.0:8642**. The gateway loads **all** configured platforms (QQ bot, etc.) along with the API server.

**To run ONLY the API server** (no other platforms), pass a minimal config or use a profile.

### Step 3: Find WSL's IP from Windows

Run this inside WSL:

```bash
ip route show default | grep via | awk '{print $3}'
```

Returns something like `172.26.32.1`. This is the WSL2 gateway IP that Windows can reach.

### Step 4: Configure hermes-desktop

In hermes-desktop → Connection Settings → Remote:
- **Remote URL**: `http://172.26.32.1:8642` (use your actual IP)
- **API Key**: the key you set in Step 1
- Connection mode: **Remote** (not SSH)

### Troubleshooting

| Symptom | Fix |
|---------|-----|
| Connection refused | Ensure `hermes gateway run` is running and port 8642 is listening (`ss -tlnp \| grep 8642`) |
| 403 Forbidden | API key mismatch — check `platforms.api_server.key` in config.yaml |
| WSL IP changes after restart | It's stable per WSL2 session. Re-check with `ip route` after WSL restart |
| Windows can't reach the IP | Check Windows Firewall — WSL2 is on a virtual network, but Windows Defender may block inbound |
| Port 8642 in use | Change port: `hermes config set platforms.api_server.port 8643` |

## Option B: SSH Tunnel Mode — Full Feature Parity

Uses hermes-desktop's SSH Tunnel mode to proxy ALL screens (chat, sessions, skills, memory, etc.) via SSH.

### Step 1: Enable SSH Server in WSL

```bash
sudo apt update && sudo apt install -y openssh-server
sudo service ssh start

# Optional: enable on WSL boot
echo -e "[boot]\ncommand = service ssh start" | sudo tee -a /etc/wsl.conf
```

### Step 2: Configure SSH Key Auth

```bash
# On Windows, generate key (in PowerShell):
#   ssh-keygen -t ed25519

# Copy public key to WSL:
#   type ~\.ssh\id_ed25519.pub | clip
# Then in WSL:
#   mkdir -p ~/.ssh && chmod 700 ~/.ssh
#   echo "your-public-key" >> ~/.ssh/authorized_keys
#   chmod 600 ~/.ssh/authorized_keys
```

### Step 3: Find WSL Hostname/IP

```bash
hostname
# or
ip route show default
```

Windows can often reach WSL via `localhost` for SSH (Windows 10 build 19041+). If not, use the WSL IP from Step 3 of Option A.

### Step 4: Configure hermes-desktop

In hermes-desktop → Connection:
- Mode: SSH Tunnel
- Host: WSL hostname or IP
- Port: 22
- User: your WSL username
- Auth: SSH key (point to Windows `~/.ssh/id_ed25519`)

Full feature parity — chat, sessions, skills, memory, profiles, tools, gateway, logs all work.

## Option C: Local Mode (WSL filesystem access)

hermes-desktop can run in Local mode if it can read WSL's `~/.hermes/` directory.
Windows can access WSL files via `\\wsl.localhost\<distro>\home\<user>\.hermes\`.

**However:** Local mode requires Hermes to also be installed on the Windows side
(or at least the CLI binary) to spawn agent processes. This is the most complex path.
Prefer Option A or B.

## Reference: API Server Endpoints

The built-in API server (`gateway/platforms/api_server.py`) exposes:

| Endpoint | Purpose |
|----------|---------|
| `POST /v1/chat/completions` | OpenAI-compatible Chat Completions |
| `POST /v1/responses` | OpenAI Responses API (stateful) |
| `GET /v1/models` | List available models |
| `POST /v1/runs` | Start a run (returns run_id immediately) |
| `GET /v1/runs/{run_id}` | Retrieve run status |
| `GET /v1/runs/{run_id}/events` | SSE stream of lifecycle events |
| `POST /v1/runs/{run_id}/stop` | Interrupt a running agent |
| `GET /health` | Health check |
| `GET /health/detailed` | Rich status for dashboard probing |

Default: `127.0.0.1:8642` (localhost only — safe without API key).  
For WSL→Windows access: must bind to `0.0.0.0` with an API key.

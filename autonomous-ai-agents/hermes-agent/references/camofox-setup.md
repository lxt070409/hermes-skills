# Camofox Browser Setup Reference

> Camofox is a self-hosted Node.js server wrapping Camoufox (a Firefox fork with C++ fingerprint spoofing). Provides local anti-detection browsing without cloud dependencies. Exposes a REST API that maps 1:1 to Hermes' browser tool interface.

## Architecture

```
Camofox server (Node.js + Camoufox Firefox fork)
  Port: 9377 (default)
  Exposes: REST API + optional VNC (6080/5901)
  Tool interface: accessibility snapshots with element refs, click/type/scroll, screenshots
```

When `CAMOFOX_URL` is set, all Hermes browser tools route through Camofox instead of Browserbase or agent-browser.

## Installation

### Docker (recommended)

```bash
git clone https://github.com/jo-inc/camofox-browser
cd camofox-browser

# Quick start (auto-detects arch: aarch64 on M1/M2, x86_64 on Intel)
make up

# Custom build with persistence, VNC, and larger heap
make build
mkdir -p ~/.camofox-docker
docker run -d \
  --name camofox-browser \
  --restart unless-stopped \
  -p 9377:9377 \
  -p 6080:6080 \
  -p 5901:5900 \
  -e CAMOFOX_PORT=9377 \
  -e ENABLE_VNC=1 \
  -e VNC_BIND=0.0.0.0 \
  -e VNC_RESOLUTION=1920x1080 \
  -e MAX_OLD_SPACE_SIZE=2048 \
  -v ~/.camofox-docker:/root/.camofox \
  camofox-browser:135.0.1-aarch64

# Other make targets
make down     # Stop and remove container
make reset    # Force clean rebuild (after upgrading VERSION/RELEASE)
make fetch    # Download binaries without building
make up ARCH=x86_64   # Override arch
make up VERSION=135.0.1 RELEASE=beta.24  # Override version
```

### npm

```bash
git clone https://github.com/jo-inc/camofox-browser
cd camofox-browser
npm install && npm start
```

### VNC live view

With VNC enabled, browser runs in headed mode:
- Watch live in browser: `http://localhost:6080` (noVNC)
- Native VNC client: `localhost:5901`

## Hermes Configuration

### 1. Set environment variable

Add to `~/.hermes/.env`:

```bash
CAMOFOX_URL=http://localhost:9377
```

### 2. Enable browser toolset

```bash
hermes tools enable browser
```

Then `/reset` to pick up the change.

### 3. Set engine to camofox (optional but recommended)

In `~/.hermes/config.yaml`:

```yaml
browser:
  engine: camofox    # default: auto — explicit avoids ambiguity
```

### 4. Verify

```bash
curl -s http://localhost:9377/health
```

A healthy response returns `{"ok":true,"engine":"camoufox","browserConnected":false,...}`.
The `browserConnected` field stays `false` until the first tab is created (lazy browser init).

## Persistent Sessions

By default, each Camofox session gets a random identity — cookies/logins reset on restart.

### Enable persistence

Edit `~/.hermes/config.yaml`:

```yaml
browser:
  camofox:
    managed_persistence: true
```

⚠️ **Common pitfall:** the nested path `browser.camofox.managed_persistence` matters. Writing `managed_persistence: true` at the top level is silently ignored.

What Hermes does:
- Sends a deterministic profile-scoped `userId` to Camofox
- Skips server-side context destruction on cleanup
- Scopes `userId` to the active Hermes profile

What Hermes does NOT do:
- It does not force persistence on the Camofox server — the server must honor the stable `userId` by mapping it to a persistent Firefox profile directory

Verification: sign into a site, end the task, start a new browser task — should still be logged in.

State location: Hermes derives `userId` from `~/.hermes/browser_auth/camofox/`. Actual browser profile data lives on the Camofox server side, keyed by `userId`.

## Externally Managed Sessions

When another app drives the visible Camofox browser, configure Hermes to operate inside that same identity:

| Setting | Env var | Effect |
|---------|---------|--------|
| `browser.camofox.user_id` | `CAMOFOX_USER_ID` | Camofox `userId` — setting this opts into "externally managed" mode |
| `browser.camofox.session_key` | `CAMOFOX_SESSION_KEY` | `sessionKey` / `listItemId` for matching tabs |
| `browser.camofox.adopt_existing_tab` | `CAMOFOX_ADOPT_EXISTING_TAB` | Reuse existing tab before creating new one |

Env vars take precedence over config.yaml.

Tab adoption flow:
1. First browser tool call → `GET /tabs?userId=<user_id>`
2. Match by `session_key` → adopt most recent matching tab
3. No match → adopt most recent tab for user
4. No tabs → fall back to creating new tab

## Troubleshooting

### uBlock Origin (UBO) addon download failure

`npm install` triggers a postinstall script that downloads Camoufox (713MB), GeoIP data (66MB), and uBlock Origin (UBO) from `addons.mozilla.org`. If the AMO download fails (network, rate-limit, or DNS issues), the script prints a warning but **creates an empty** `~/.cache/camoufox/addons/UBO/` directory.

This empty directory causes a hard error when creating tabs:

```json
{"error":"manifest.json is missing. Addon path must be a path to an extracted addon."}
```

**Quick fix** (one-time): remove the empty addon directory. Camoufox gracefully skips UBO when no path is provided:

```bash
rm -rf ~/.cache/camoufox/addons/UBO
# Then restart Camofox and verify: curl http://localhost:9377/health
```

**⚠️ Known limitation:** the Camoufox binary **recreates the empty UBO directory on restart**, so the `rm -rf` fix is temporary — it works for the current server session but the error returns after the next restart.

**Permanent fix:** create a stub `manifest.json` inside the UBO directory so the addon-path check passes:

```bash
# Stop the server, then:
rm -rf ~/.cache/camoufox/addons/UBO
mkdir -p ~/.cache/camoufox/addons/UBO

# Create a minimal stub manifest — just enough to pass the existence check
cat > ~/.cache/camoufox/addons/UBO/manifest.json << 'MANIFEST_EOF'
{
  "manifest_version": 2,
  "name": "uBlock Origin",
  "version": "0.0.0",
  "description": "Stub — addon download failed"
}
MANIFEST_EOF

# Restart the server — the stub satisfies the path check, UBO simply won't load
```

After this, the server starts without errors even across restarts. UBO will be absent (the stub is a no-op), but the browser works normally otherwise.

### postinstall takes a long time

The first `npm install` downloads ~800MB total (713MB Camoufox binary + 66MB GeoIP database). This can take 5-10 minutes depending on bandwidth. ETA jumps around — wait for completion rather than interrupting mid-way.

### Service health check

After starting Camofox, verify it's running:

```bash
curl -s http://localhost:9377/health
```

A healthy response includes `{"ok":true,"engine":"camoufox","browserConnected":false,...}`.

### Port 9377 already in use

If another process occupies port 9377, change the port via environment variable:

```bash
export CAMOFOX_PORT=9378
npm start
```

Then update `CAMOFOX_URL=http://localhost:9378` in `~/.hermes/.env`.

## Source Code (Hermes)

| File | Purpose |
|------|---------|
| `tools/browser_camofox.py` | Main backend — REST API client, health checks, VNC discovery |
| `tools/browser_camofox_state.py` | Persistent identity state management |
| `tools/browser_tool.py` | Browser tool routing — chooses camofox vs cloud vs local |

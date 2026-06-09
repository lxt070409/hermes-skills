# Windows Edge from WSL: CDP Pipe vs Port

## The Problem

Playwright's `chromium.launch()` uses `--remote-debugging-pipe` by default.
This communicates with the browser process via Unix-style file descriptors (pipes).

When launching Windows Edge **from WSL**, the Edge process runs on the Windows side.
File descriptors **do not cross the OS boundary**, so pipe-based CDP fails:

```
ERROR:chrome\app\chrome_main_delegate.cc:1506] Remote debugging pipe file descriptors are not open.
```

The process exits with code 13.

## Attempted Fix: Port-based CDP

```js
// Start Edge with debugging port
const proc = spawn(EDGE_PATH, [
  '--remote-debugging-port=9222',
  '--no-first-run',
  '--no-default-browser-check',
  '--user-data-dir=C:\\temp\\playwright-profile',
  '--new-window about:blank',
]);

// Connect via CDP
const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
```

Edge does start (visible in tasklist), but the CDP port does not bind reliably.
`curl http://127.0.0.1:9222/json/version` returns empty — no HTTP response.

## Root Cause (speculative)

- Edge's single-instance mode may intercept the launch and ignore the debugging port flag
- Edge may require a profile that already has remote debugging enabled
- Chrome's `--remote-debugging-port` flag behavior differs from Edge's on newer versions
- WSL/Windows port forwarding may interfere

## Recommendation

**Do not use Windows Edge for Playwright automation from WSL.**

Instead, install Google Chrome inside WSL via apt:

```bash
wget -q -O /tmp/chrome.deb https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo apt install -y /tmp/chrome.deb
```

Then use `executablePath: '/usr/bin/google-chrome'` with Playwright's normal `chromium.launch()`.
This works reliably with both pipe-based and port-based CDP.

## If You Must Use Windows Edge

The only reliable cross-OS approach would be:
1. Start Edge on Windows side manually with `--remote-debugging-port=9222` via cmd/PowerShell
2. Confirm the port is open (`curl http://localhost:9222/json/version` from Windows)
3. Connect from WSL using `connectOverCDP` (127.0.0.1 should route through Windows → WSL shared localhost)

But this adds a manual startup step and is fragile. Not recommended for automation.

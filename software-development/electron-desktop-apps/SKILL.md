---
name: electron-desktop-apps
description: Build, debug, and deploy Electron desktop applications — transparent/frameless windows, binary installation, IPC patterns, multi-window architecture, LLM API integration, and native platform quirks.
---

# Electron Desktop Apps

## Triggers
- User wants a desktop app / desktop pet / transparent window app
- User encounters Electron binary download failures (`path.txt` errors, `fetch failed`)
- User needs to configure Electron for network-restricted environments (China mirrors)
- User wants multi-window Electron app (separate windows for different functions)
- User wants LLM/API integration in an Electron app

## Setup & Binary Installation

### Normal install
```bash
npm install electron --save-dev
```

### China/network-restricted environments
```bash
# Set mirror BEFORE install (Windows PowerShell)
$env:ELECTRON_MIRROR="https://npmmirror.com/mirrors/electron/"
npm install

# Or manually download binary:
curl -o electron.zip https://npmmirror.com/mirrors/electron/<VERSION>/electron-v<VERSION>-win32-x64.zip
Expand-Archive electron.zip -DestinationPath node_modules/electron/dist/ -Force
"electron.exe" | Out-File -Encoding ascii node_modules/electron/path.txt
```

> **⚠️ path.txt content**: Electron's `getElectronPath()` does `path.join(__dirname, 'dist', path.txt_content)`. So `path.txt` should contain **only the filename** (e.g. `electron.exe`), NOT `dist/electron.exe` — that creates a double `dist/dist/` path.

### Recovering a stripped binary installation

When `node_modules/electron/` has been cleaned down to only `dist/` (missing `index.js`, `package.json`, `path.txt`, `.bin/`), npm cannot resolve the `electron` command. Recreate the package skeleton:

```bash
# 1. Create the entry point
cat > node_modules/electron/index.js << 'JSEOF'
const fs = require('fs');
const path = require('path');
const pathFile = path.join(__dirname, 'path.txt');
let executablePath;
try {
  executablePath = fs.readFileSync(pathFile, 'utf-8').trim();
} catch (_) {
  executablePath = 'electron.exe';
}
const distPath = path.join(__dirname, 'dist', executablePath);
module.exports = distPath;
JSEOF

# 2. path.txt (plain filename, no dist/ prefix)
echo -n 'electron.exe' > node_modules/electron/path.txt

# 3. package.json
echo '{ "name": "electron", "version": "42.2.0", "main": "index.js" }' > node_modules/electron/package.json

# 4. .bin wrapper (Windows)
mkdir -p node_modules/.bin
echo '@echo off' > node_modules/.bin/electron.cmd
echo '"%~dp0..\electron\dist\electron.exe" %*' >> node_modules/.bin/electron.cmd
```

### Recovering missing runtime files in dist/

If `node_modules/electron/dist/` has `electron.exe` but is **missing runtime files** (`icudtl.dat`, `snapshot_blob.bin`, `v8_context_snapshot.bin`, `chrome_*.pak`, `locales/`), Electron crashes on launch with `Invalid file descriptor to ICU data received`.

**Fix**: Extract missing files from a backup Electron zip using Python (works from WSL):

```python
import zipfile, os
src = 'electron-v<VERSION>-win32-x64.zip'
dst = 'node_modules/electron/dist/'
with zipfile.ZipFile(src, 'r') as z:
    for item in z.namelist():
        z.extract(item, dst)
```

If no backup zip, re-download and extract:
```bash
curl -Lo /tmp/e.zip https://npmmirror.com/mirrors/electron/<VER>/electron-v<VER>-win32-x64.zip
python3 -c "import zipfile; z=zipfile.ZipFile('/tmp/e.zip'); z.extractall('node_modules/electron/dist/')"
```

### Verify binary
```bash
npx electron --version
```

## Transparent Frameless Window Pattern

### Main process (`main.js`)
```js
mainWindow = new BrowserWindow({
  transparent: true,
  frame: false,
  resizable: true,       // set resizable:true for expandable chat panels
  skipTaskbar: true,
  alwaysOnTop: true,
  hasShadow: false,
  type: 'toolbar',
  show: false,           // start hidden, show after ready
  webPreferences: {
    preload: path.join(__dirname, 'preload.js'),
    contextIsolation: true,
    nodeIntegration: false,
  },
});
```

### Dragging (manual via IPC — no `-webkit-app-region`)
Do NOT use `-webkit-app-region: drag` — it consumes mouse events. Use IPC-based drag instead.

**preload.js** — expose via contextBridge:
```js
contextBridge.exposeInMainWorld('electronAPI', {
  sendDragStart: (screenX, screenY) => ipcRenderer.send('drag-start', { screenX, screenY }),
  sendDragMove: (screenX, screenY) => ipcRenderer.send('drag-move', { screenX, screenY }),
  sendDragEnd: () => ipcRenderer.send('drag-end'),
});
```

**main.js** — handle drag:
```js
let dragState = null;
ipcMain.on('drag-start', (_, { screenX, screenY }) => {
  const [winX, winY] = mainWindow.getPosition();
  dragState = { winX, winY, screenX, screenY };
});
ipcMain.on('drag-move', (_, { screenX, screenY }) => {
  if (!dragState) return;
  mainWindow.setPosition(dragState.winX + (screenX - dragState.screenX), dragState.winY + (screenY - dragState.screenY));
});
ipcMain.on('drag-end', () => { saveWindowPos(); dragState = null; });
```

**renderer**:
```js
container.addEventListener('mousedown', (e) => {
  if (e.button === 2) return;
  window.electronAPI.sendDragStart(e.screenX, e.screenY);
});
document.addEventListener('mousemove', (e) => {
  if (!isDragging) return;
  window.electronAPI.sendDragMove(e.screenX, e.screenY);
});
document.addEventListener('mouseup', () => {
  if (!isDragging) return;
  window.electronAPI.sendDragEnd();
});
```

### Right-click context menu
Renderer: `contextmenu` event → `sendContextMenu()`. Main: `Menu.buildFromTemplate([...]).popup({ window: mainWindow })`.

### Hide to tray / background running
```js
// Prevent close → quit
mainWindow.on('close', (e) => { e.preventDefault(); mainWindow.hide(); });
app.on('window-all-closed', () => {});  // no-op

// Global shortcut toggle
const { globalShortcut } = require('electron');
globalShortcut.register('CommandOrControl+Shift+H', () => {
  mainWindow.isVisible() ? mainWindow.hide() : mainWindow.show();
});
app.on('will-quit', () => globalShortcut.unregisterAll());
```

### Window position persistence
Save position to a JSON file on every move/resize. Restore on startup.

```js
function saveWindowPos() {
  const [x, y] = mainWindow.getPosition();
  const [w, h] = mainWindow.getSize();
  fs.writeFileSync('winpos.json', JSON.stringify({ x, y, width: w, height: h }));
}
mainWindow.on('move', saveWindowPos);
mainWindow.on('resize', saveWindowPos);

// Restore on startup (after loadFile):
try {
  const saved = JSON.parse(fs.readFileSync('winpos.json', 'utf-8'));
  if (saved) mainWindow.setPosition(saved.x, saved.y);
} catch (_) {}
```

### Bottom-anchored window resize
When the window grows (e.g., chat panel opens), keep the bottom edge fixed:
```js
ipcMain.on('pet-resize-window', (_, { width, height }) => {
  const [cx, cy] = mainWindow.getPosition();
  const [, oldH] = mainWindow.getSize();
  const bottom = cy + oldH;
  mainWindow.setBounds({ x: cx, y: bottom - height, width, height });
});
```

## Multi-Window Architecture

Create secondary BrowserWindows for auxiliary functions (chat input, settings, etc.):

### Pattern: main process manages windows via closure
```js
let chatInputWin = null;
function toggleChatInput() {
  if (chatInputWin && !chatInputWin.isDestroyed()) {
    chatInputWin.focus();
    return;
  }
  const { screen } = require('electron');
  const pd = screen.getPrimaryDisplay();
  chatInputWin = new BrowserWindow({
    width: 340,
    height: 52,
    x: Math.round(pd.workAreaSize.width * 0.2),
    y: pd.workAreaSize.height - 62,   // bottom edge of screen
    transparent: true,
    frame: false,
    skipTaskbar: true,
    alwaysOnTop: true,
    show: false,     // show after ready-to-show
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),  // same preload for all windows
      contextIsolation: true,
      nodeIntegration: false,
    },
  });
  chatInputWin.loadFile(path.join(__dirname, 'renderer', 'chat-input.html'));
  chatInputWin.once('ready-to-show', () => chatInputWin.show());
  chatInputWin.on('closed', () => { chatInputWin = null; });
}
```

### Key points:
- **Same preload for all windows** — `electronAPI` is available identically in every window
- **Window-scoped IPC** — `ipcMain.on` is process-wide; receivers can discriminate by window using `event.sender` if needed
- **Closure over `chatInputWin`** — the function lives inside `createWindow()` and captures `mainWindow` for relay

## IPC Relay Between Windows

When window A needs to communicate to window B, use the main process as a relay:

```js
// Window A sends to main:
ipcRenderer.send('chat-speak-to-pet', text);

// Main process receives and forwards to window B:
ipcMain.on('chat-speak-to-pet', (_, text) => {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('pet-show-speech', text);
  }
});

// Window B listens:
ipcRenderer.on('pet-show-speech', (_, text) => showSpeech(text));
```

This works across any number of windows — the main process has references to all of them.

## LLM / API Integration via ipcMain.handle

Use `ipcMain.handle` + `ipcRenderer.invoke` for request-response patterns (e.g., chat API calls):

```js
// config.json
{ "api": { "apiKey": "sk-...", "model": "deepseek-v4-flash", "endpoint": "https://api.deepseek.com" } }

// main.js
ipcMain.handle('chat-send', async (event, messages) => {
  const apiKey = config.api.apiKey;
  if (!apiKey) return '请先配置 API 密钥';

  const body = {
    model: config.api.model || 'deepseek-chat',
    messages: [{ role: 'system', content: config.character.systemPrompt }, ...messages],
    max_tokens: 200,
    temperature: 0.8,
  };

  const res = await fetch(`${config.api.endpoint}/v1/chat/completions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Authorization': `Bearer ${apiKey}` },
    body: JSON.stringify(body),
    signal: AbortSignal.timeout(15000),   // REQUIRED — prevents hanging
  });
  const data = await res.json();
  return data.choices[0].message.content;
});

// preload.js
chatSend: (messages) => ipcRenderer.invoke('chat-send', messages),
```

### Key points:
- **Always set `AbortSignal.timeout`** on fetch calls from main process — without it, a blocked network request hangs forever (common behind GFW or corporate proxies)
- **Config file at project root** — `config.json` with apiKey, model, endpoint, character settings
- **Return string for errors** — the invoke promise resolves with the error message; the renderer can display it in a placeholder or speech bubble
- **Catch in renderer** — for debugging, show error messages in the input placeholder rather than swallowing them

## Image Loading via IPC (Bypass file:// Restrictions)

When using `file://` protocol (Electron loading local HTML), CSP and security policies may block loading image files. Solution: read the file in main process, send as base64 data URL:

```js
// main.js
const fs = require('fs');
ipcMain.handle('get-image-data', async (event, imageName) => {
  const imagePath = path.join(__dirname, 'renderer', 'assets', imageName);
  const data = fs.readFileSync(imagePath);
  const ext = path.extname(imageName).slice(1).toLowerCase();
  const mime = ext === 'png' ? 'png' : 'jpeg';
  return `data:image/${mime};base64,${data.toString('base64')}`;
});

// preload.js
getImageData: (name) => ipcRenderer.invoke('get-image-data', name),

// renderer
window.electronAPI.getImageData('yaoguang.png').then(dataUrl => { img.src = dataUrl; });
```

## IPC Safety Rules
- Always `contextIsolation: true` + `preload.js` — never `nodeIntegration: true`
- `require('electron')` does NOT work in the renderer — use contextBridge only
- `ipcRenderer.send` vs `ipcRenderer.invoke`: use `send` + `on` for fire-and-forget; use `invoke` + `handle` for request-response

## Pitfalls
1. **`-webkit-app-region: drag` suppresses mouse events** — for manual drag, remove it and use IPC-based drag.
2. **path.txt double-dist** — `getElectronPath()` does `path.join(__dirname, 'dist', path.txt_content)`; path.txt should contain only `electron.exe`.
3. **path.txt Windows encoding (\\r\\n)** — `Out-File -Encoding ascii` adds `\\r\\n` which corrupts the path. Use `Set-Content -NoNewline` or `[System.IO.File]::WriteAllText()`.
4. **Electron binary in China** — set `ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/` before npm install, or manually download the zip.
5. **CSP blocks local images (file:// protocol)** — don't rely on file:// path loading; use the IPC base64 workaround (read in main process, send via handle/invoke).
6. **Chinese/Unicode filenames in assets** — Electron can fail to load files with non-ASCII characters. Rename to ASCII-safe names (e.g., `爻光.png` → `yaoguang.png`).
7. **Separate BrowserWindows need relay** — use ipcMain.on in main process to receive from one window and `mainWindow.webContents.send()` to forward to another.
8. **Close-to-tray** — `mainWindow.on('close', (e) => { e.preventDefault(); mainWindow.hide(); })` prevents quit on close. Set `app.on('window-all-closed', () => {})` to no-op.
9. **Fetch API calls hang without timeout** — always use `AbortSignal.timeout(ms)` on fetch calls in the main process.
10. **Secondary window positioning** — use `screen.getPrimaryDisplay().workAreaSize` to get usable screen dimensions. Position at bottom: `y = workAreaSize.height - windowHeight - margin`.
11. **Same preload for all windows** — the same `preload.js` can serve multiple BrowserWindows; all windows in the same app share `ipcMain` handlers.
12. **Stripped `node_modules/electron/` = npm can't find binary** — `electron.exe` in `dist/` alone isn't enough. The package needs `index.js`, `package.json`, `path.txt`, and `.bin/electron.cmd` for npm to resolve it. See "Recovering a stripped binary installation" above.
13. **Missing `icudtl.dat` crashes on launch** — Electron's ICU data file is critical. If removed during cleanup, extract from the original zip. Without it you get `Invalid file descriptor to ICU data received`.
14. **`dist/` needs all runtime files, not just `electron.exe`** — `icudtl.dat`, `snapshot_blob.bin`, `v8_context_snapshot.bin`, `chrome_*.pak`, `locales/` are all required. A backup `electron.zip` is the easiest recovery path.

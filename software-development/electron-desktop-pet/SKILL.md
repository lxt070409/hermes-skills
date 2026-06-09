---
name: electron-desktop-pet
description: "Build frameless transparent-window desktop pets with Electron — character display, speech bubbles, LLM chat integration, and always-on-top interaction patterns."
version: 1.2.0
author: Hermes Agent
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [electron, desktop-app, transparent-window, frameless, always-on-top, desktop-pet, ai-chat, canvas, umbrella]
    related_skills: [electron-desktop-apps]
  curator:
    umbrella: true
    absorbs: [desktop-pets, electron-transparent-window]
---

# Electron Desktop Pet 🎵

> Build a transparent, always-on-top desktop pet character using Electron. Full walkthrough from project scaffolding to LLM-integrated chat.

## Architecture Overview

```
project/
├── package.json          # electron devDependency + npm start
├── main.js               # Electron main process (window mgmt, IPC handlers, LLM API calls)
├── preload.js            # Context bridge (secure IPC API exposed to renderer)
├── config.json           # API key, endpoint, character system prompt
└── renderer/
    ├── index.html         # Entry point (img + speech bubble + chat input)
    ├── style.css          # Transparent background, animations, chat input
│   ├── pet.js             # Character logic (image loading, speech, interactions)
│   ├── chat-input.html    # Separate chat input window (desktop-bottom bar)
│   ├── chat-input.css     # Chat bar styling
│   ├── chat-input.js      # Chat input send/receive logic
│   └── assets/            # Character images (PNG with transparency)
```

## Core Patterns

### 1. Transparent Frameless Window

```js
// main.js — BrowserWindow config
mainWindow = new BrowserWindow({
  transparent: true,
  frame: false,
  resizable: false,
  skipTaskbar: true,
  alwaysOnTop: true,
  hasShadow: false,
  type: 'toolbar',
  webPreferences: {
    preload: path.join(__dirname, 'preload.js'),
    contextIsolation: true,
    nodeIntegration: false,
  },
});
```

**Key details:**
- `transparent: true` + `frame: false` = invisible background, visible content only
- `skipTaskbar: true` = stays off the taskbar (true desktop pet)
- `alwaysOnTop: true` = always visible above other windows
   - `type: 'toolbar'` = reduces window manager interference on some platforms
- `show: false` = start in background (tray only), useful for background-running pets

### Background Launch & Close-to-Tray

Start the pet silently (background-only) by using `show: false` and handling the `close` event:

```js
// main.js — BrowserWindow config
show: false,  // start hidden, only tray visible

// main.js — after createWindow()
mainWindow.on('close', (e) => {
  e.preventDefault();   // prevent quit
  mainWindow.hide();    // hide to tray instead
});
```

Show the window when ready:

```js
// main.js — at end of createWindow()
if (!mainWindow.isVisible()) {
  mainWindow.show();    // or keep hidden for pure background start
}
```

### 2. IPC-Based Window Dragging

**Never use `-webkit-app-region: drag`** for desktop pets — it suppresses mouse events, making interactions impossible. Instead, handle dragging manually via IPC:

```js
// main.js
let dragState = null;
ipcMain.on('drag-start', (_, { screenX, screenY }) => {
  const [winX, winY] = mainWindow.getPosition();
  dragState = { winX, winY, screenX, screenY };
});
ipcMain.on('drag-move', (_, { screenX, screenY }) => {
  if (!dragState) return;
  mainWindow.setPosition(
    dragState.winX + (screenX - dragState.screenX),
    dragState.winY + (screenY - dragState.screenY)
  );
});
ipcMain.on('drag-end', () => { dragState = null; });
```

```js
// preload.js
sendDragStart: (screenX, screenY) => ipcRenderer.send('drag-start', { screenX, screenY }),
sendDragMove: (screenX, screenY) => ipcRenderer.send('drag-move', { screenX, screenY }),
sendDragEnd: () => ipcRenderer.send('drag-end'),
```

```js
// pet.js — renderer event handlers
canvas.addEventListener('mousedown', (e) => {
  if (e.button === 2) return;
  if (window.electronAPI) window.electronAPI.sendDragStart(e.screenX, e.screenY);
});
document.addEventListener('mousemove', (e) => {
  if (window.electronAPI) window.electronAPI.sendDragMove(e.screenX, e.screenY);
});
document.addEventListener('mouseup', () => {
  if (window.electronAPI) window.electronAPI.sendDragEnd();
});
```

### 3. Image Loading in Electron (file:// protocol workaround)

**Fatal pitfall:** Electron with `contextIsolation: true` and `file://` protocol **cannot reliably load local images** through `<img src="...">` or `new Image()`. The image may appear loaded (onload fires) but never renders visually.

**Definitive fix:** Read the image in the main process and send it as a base64 data URL via IPC.

```js
// main.js
const fs = require('fs');
const path = require('path');

ipcMain.handle('get-image-data', async (event, imageName) => {
  const imagePath = path.join(__dirname, 'renderer', 'assets', imageName);
  const data = fs.readFileSync(imagePath);
  const ext = path.extname(imageName).slice(1).toLowerCase();
  const mime = ext === 'png' ? 'png' : 'jpeg';
  return `data:image/${mime};base64,${data.toString('base64')}`;
});
```

```js
// preload.js
getImageData: (name) => ipcRenderer.invoke('get-image-data', name),
```

```js
// pet.js — use in renderer
if (window.electronAPI) {
  window.electronAPI.getImageData('yaoguang.png').then(dataUrl => {
    img.src = dataUrl;
  });
}
```

### 4. Right-Click Context Menu

```js
// main.js
ipcMain.on('pet-context-menu', () => {
  const menu = Menu.buildFromTemplate([
    { label: '🎵 Action 1', click: () => mainWindow.webContents.send('pet-action', 'action1') },
    { label: '😴 Action 2', click: () => mainWindow.webContents.send('pet-action', 'action2') },
    { type: 'separator' },
    { label: '✋ Quit', click: () => { app.quit(); } },
  ]);
  menu.popup({ window: mainWindow });
});
```

```js
// preload.js
sendContextMenu: () => ipcRenderer.send('pet-context-menu'),
```

```js
// pet.js
container.addEventListener('contextmenu', (e) => {
  e.preventDefault();
  if (window.electronAPI) window.electronAPI.sendContextMenu();
});
```

### 5. LLM Chat Integration (OpenAI-Compatible API)

```js
// config.json
{
  "api": {
    "endpoint": "https://api.deepseek.com",
    "model": "deepseek-chat",
    "apiKey": "sk-your-key-here"
  },
  "character": {
    "name": "爻光",
    "systemPrompt": "你是一个温柔的桌面宠物..."
  }
}
```

```js
// main.js — read config on startup
let config = {};
try {
  config = JSON.parse(fs.readFileSync(path.join(__dirname, 'config.json'), 'utf-8'));
} catch (e) {
  config = { api: { apiKey: '' } };
}

// IPC handler
ipcMain.handle('chat-send', async (event, messages) => {
  const apiKey = config.api.apiKey;
  if (!apiKey) return '请先配置 API 密钥 ♪';

  const body = {
    model: config.api.model || 'deepseek-chat',
    messages: [
      { role: 'system', content: config.character.systemPrompt },
      ...messages,
    ],
    max_tokens: 200,
    temperature: 0.8,
  };

  const res = await fetch(`${config.api.endpoint}/v1/chat/completions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${apiKey}`,
    },
    body: JSON.stringify(body),
  });

  const data = await res.json();
  return data.choices[0].message.content;
});
```

```js
// preload.js
chatSend: (messages) => ipcRenderer.invoke('chat-send', messages),
```

```js
// pet.js — usage
async function sendChatMessage(text) {
  state.chatHistory.push({ role: 'user', content: text });
  const reply = await window.electronAPI.chatSend(state.chatHistory);
  state.chatHistory.push({ role: 'assistant', content: reply });
  showSpeech(reply, 5000);
}
```

### 6. Dynamic Window Resizing

When the image loads at a different size than the default window, resize the Electron window to match:

```js
// pet.js (renderer)
img.onload = function() {
  const w = Math.round(img.naturalWidth * scale);
  const h = Math.round(img.naturalHeight * scale);
  container.style.width = w + 'px';
  container.style.height = h + 'px';
  if (window.electronAPI) {
    window.electronAPI.sendResizeWindow({ width: w, height: h });
  }
};
```

```js
// main.js
ipcMain.on('pet-resize-window', (_, { width, height }) => {
  if (mainWindow && !mainWindow.isDestroyed()) {
    const [cx, cy] = mainWindow.getPosition();
    mainWindow.setBounds({ x: cx, y: cy, width, height });
  }
});
```

### 7. Window Position Persistence

Save and restore the window position so the pet reappears where the user left it:

```js
// main.js — save on move/resize
function saveWindowPos() {
  const [x, y] = mainWindow.getPosition();
  const [w, h] = mainWindow.getSize();
  fs.writeFileSync(path.join(__dirname, 'winpos.json'), JSON.stringify({ x, y, width: w, height: h }));
}

mainWindow.on('move', saveWindowPos);
mainWindow.on('resize', saveWindowPos);

// Restore on startup (after loadFile)
try {
  const saved = JSON.parse(fs.readFileSync(path.join(__dirname, 'winpos.json'), 'utf-8'));
  if (saved && saved.x !== undefined) mainWindow.setPosition(saved.x, saved.y);
  if (saved.width) mainWindow.setSize(saved.width, saved.height);
} catch (_) { /* first run — use default center */ }
```

Use `center: true` in BrowserWindow as the fallback default position, overwritten by saved winpos.json.

### 8. Separate Chat Input Window (desktop-bottom bar)

For a chat UX that doesn't block the character, open a **second BrowserWindow** at the bottom of the screen. The character stays fully visible while the user types.

```html
<!-- renderer/chat-input.html — separate window -->
<div id="chat-bar">
  <span id="chat-title">爻光</span>
  <input id="chat-input" type="text" placeholder="说点什么…" maxlength="500">
  <button id="chat-send">发送</button>
</div>
```

```css
/* renderer/chat-input.css */
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 100%; height: 100%; overflow: hidden; background: transparent; font-family: inherit; }
#chat-bar {
  display: flex; align-items: center; gap: 8px;
  padding: 8px 12px;
  background: rgba(10, 14, 28, 0.75);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(100, 140, 220, 0.2);
  border-radius: 10px; margin: 4px;
}
#chat-input { flex: 1; padding: 6px 10px; border-radius: 7px; border: 1px solid rgba(100,140,220,0.2); background: rgba(20,25,50,0.4); color: rgba(220,230,255,0.9); font-size: 13px; outline: none; }
#chat-send { padding: 6px 14px; border: none; border-radius: 7px; background: rgba(80,130,230,0.35); color: rgba(220,235,255,0.85); font-size: 12px; cursor: pointer; }
```

```js
// renderer/chat-input.js
const input = document.getElementById('chat-input');
const sendBtn = document.getElementById('chat-send');
let chatHistory = [];
let waiting = false;

async function sendMessage() {
  const msg = input.value.trim();
  if (!msg || waiting) return;
  waiting = true; input.value = '';
  chatHistory.push({ role: 'user', content: msg });
  try {
    const reply = await window.electronAPI.chatSend(chatHistory);
    chatHistory.push({ role: 'assistant', content: reply });
    window.electronAPI.showPetSpeech(reply);  // show reply in pet's speech bubble
  } catch (_) {}
  waiting = false; input.focus();
}
input.addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); sendMessage(); } });
sendBtn.addEventListener('click', sendMessage);
```

```js
// main.js — create window at bottom-right of screen
let chatInputWin = null;
function toggleChatInput() {
  if (chatInputWin && !chatInputWin.isDestroyed()) { chatInputWin.focus(); return; }
  const { screen } = require('electron');
  const { width: sw, height: sh } = screen.getPrimaryDisplay().workAreaSize;

  chatInputWin = new BrowserWindow({
    width: 340, height: 52,
    x: sw - 360, y: sh - 62,
    transparent: true, frame: false, skipTaskbar: true, alwaysOnTop: true, show: false,
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, nodeIntegration: false },
  });
  chatInputWin.loadFile(path.join(__dirname, 'renderer', 'chat-input.html'));
  chatInputWin.once('ready-to-show', () => chatInputWin.show());
  chatInputWin.on('closed', () => { chatInputWin = null; });
}

// Wire the menu to toggleChatInput instead of sending 'pet-action' to the pet window
{ label: '💬 聊聊天', click: () => toggleChatInput() },
```

```js
// main.js — relay IPC from chat input window to pet window
ipcMain.on('chat-speak-to-pet', (_, text) => {
  if (mainWindow && !mainWindow.isDestroyed()) {
    mainWindow.webContents.send('pet-show-speech', text);
  }
});
```

```js
// preload.js — add for chat input window
focusPetWindow: () => ipcRenderer.send('focus-pet-window'),
showPetSpeech: (text) => ipcRenderer.send('chat-speak-to-pet', text),

// main.js — focus pet when user sends a message
ipcMain.on('focus-pet-window', () => {
  if (mainWindow && !mainWindow.isDestroyed()) { mainWindow.show(); mainWindow.focus(); }
});
```

This pattern keeps the pet window clean — no overlays, no size changes. The input bar is thin (52px), unobtrusive, and positioned at the desktop bottom edge.

### 9. Transparent Speech Bubble (right-side positioning)

For a clean overlay that doesn't block the character — positioned to the right side:

```css
#speech-bubble {
  position: absolute;
  top: -80px;           /* above the character */
  right: 10px;          /* right side */
  left: auto;           /* override default left */
  transform: none;
  background: transparent;
  border: none;
  padding: 4px 0;
  max-width: 220px;
  z-index: 10;
  opacity: 0;
  transition: opacity 0.3s ease;
  pointer-events: none;
}
#speech-bubble.visible { opacity: 1; }

#speech-text {
  color: rgba(220, 230, 255, 0.9);
  text-shadow: 0 1px 4px rgba(0, 0, 0, 0.4);  /* readability on light backgrounds */
  font-size: 13px;
  text-align: right;    /* right-align text */
}

.bubble-tail { display: none; }  /* no tail for transparent bubbles */
```

### 10. System Tray

```js
// main.js
const { Tray, Menu, nativeImage } = require('electron');

function createTray() {
  const icon = nativeImage.createEmpty();
  tray = new Tray(icon);
  tray.setToolTip('桌面宠物');
  const contextMenu = Menu.buildFromTemplate([
    { label: '显示 / 隐藏', click: () => mainWindow.isVisible() ? mainWindow.hide() : mainWindow.show() },
    { label: '退出', click: () => app.quit() },
  ]);
  tray.setContextMenu(contextMenu);
}
```

### 11. DevTools: debug vs production

```js
// main.js — comment out or guard behind a flag for release
if (process.env.DEBUG_PET) {   // only in debug mode
  mainWindow.webContents.openDevTools({ mode: 'detach' });
}
// Normal startup: no DevTools, clean experience
```

### 12. CSS Breathing Animation (img element)

Use CSS keyframe animation for gentle character breathing — much simpler than canvas-based animation:

```css
@keyframes breathe {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-4px); }
}

#pet-img {
  animation: breathe 3s ease-in-out infinite;
}
```

---

### 13. Right-Sidebar Chat Panel (Flex Layout)

> ✅ **Current recommendation** for inline chat that keeps the character visible alongside the chat. The panel sits to the right of the character image using a flex row layout. The Electron window expands horizontally when chat opens and shrinks back when closed.

This approach avoids two problems with alternatives:
- **Full overlay**: blocks the character entirely
- **Separate BrowserWindow (Section 8)**: two windows to manage, IPC relay needed

#### CSS — Chat panel as right sidebar

```css
/* Chat panel — positioned as flex child on the right */
#chat-panel {
  display: none;           /* hidden by default */
  flex-direction: column;
  width: 300px;
  height: 100%;
  flex-shrink: 0;          /* don't compress */
  background: rgba(245, 245, 250, 0.97);
  backdrop-filter: blur(12px);
  border-left: 1px solid rgba(180, 200, 230, 0.25);
  z-index: 50;
  overflow: hidden;
}
```

When the panel is shown, the container becomes a flex row. The character image stays on the left at its explicit pixel size, and the chat panel fills the remaining right side.

#### JS — DOM restructure on first open

```js
const CHAT_PANEL_W = 300;   // panel width in px

function createChatPanel() {
  if (chatPanel) return;

  // 1. Wrap existing content (image, speech bubble, notes) in a pet-area div
  const petArea = document.createElement('div');
  petArea.id = 'pet-area';
  petArea.style.cssText = 'position:relative; flex-shrink:0;';
  while (container.firstChild) {
    petArea.appendChild(container.firstChild);
  }
  container.appendChild(petArea);

  // 2. Append chat panel as a sibling
  chatPanel = document.createElement('div');
  chatPanel.id = 'chat-panel';
  chatPanel.style.display = 'none';
  chatPanel.innerHTML = `<!-- header + messages + input -->`;
  container.appendChild(chatPanel);

  // 3. Container becomes flex row
  container.style.display = 'flex';
  container.style.flexDirection = 'row';
  container.style.alignItems = 'flex-start';
}

function openChat() {
  createChatPanel();
  chatPanel.style.display = 'flex';
  state.chatOpen = true;

  const imgW = parseInt(img.style.width) || 200;
  const imgH = parseInt(img.style.height) || 360;
  const panelH = 460;
  const newW = imgW + CHAT_PANEL_W;
  const newH = Math.max(imgH, panelH);

  // Expand container + Electron window
  container.style.width = newW + 'px';
  container.style.height = newH + 'px';
  if (window.electronAPI) {
    window.electronAPI.sendResizeWindow({ width: newW, height: newH });
  }

  setTimeout(() => chatInput.focus(), 100);
}

function closeChat() {
  chatPanel.style.display = 'none';
  state.chatOpen = false;

  const w = parseInt(img.style.width) || 200;
  const h = parseInt(img.style.height) || 360;
  container.style.width = w + 'px';
  container.style.height = h + 'px';
  if (window.electronAPI) {
    window.electronAPI.sendResizeWindow({ width: w, height: h });
  }
}
```

**Timing note:** `createChatPanel()` must be called **after** the image has loaded and its dimensions are set, because it wraps the DOM children and the container dimensions depend on image size. Call it inside `img.onload`.

#### Chat message management

```js
let chatHistory = [];

function scrollChatToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addChatMessage(text, isUser) {
  const div = document.createElement('div');
  div.className = 'chat-msg' + (isUser ? ' user' : ' ai');
  div.textContent = text;
  chatMessages.appendChild(div);
  scrollChatToBottom();
}

async function sendChatMessage() {
  if (!chatInput || state.waitingReply) return;
  const text = chatInput.value.trim();
  if (!text) return;

  chatInput.value = '';
  chatHistory.push({ role: 'user', content: text });
  addChatMessage(text, true);

  state.waitingReply = true;
  const typingDiv = document.createElement('div');
  typingDiv.className = 'chat-msg ai typing';
  typingDiv.textContent = '……';
  chatMessages.appendChild(typingDiv);

  const reply = await window.electronAPI.chatSend(chatHistory);
  if (typingDiv.parentNode) typingDiv.remove();
  chatHistory.push({ role: 'assistant', content: reply });
  addChatMessage(reply, false);
  state.waitingReply = false;
}
```

#### Design considerations

- **Window position on resize**: The `pet-resize-window` IPC handler should anchor to the bottom edge (`y: bottom - height`) so the window doesn't jump upward when expanding.
- **Speech bubble stays with the character**: Speech bubble uses `position: absolute` inside `#pet-area`, so it floats above the character even when the chat panel is open.
- **Light color palette**: The right-sidebar uses white/near-white backgrounds (not dark overlay), matching a text-chat aesthetic. For a dark theme, swap `background` and text colors.

### 14. Resizable Chat Window

Make the Electron window resizable so the chat panel can scale when the user drags edges:

```js
// main.js
resizable: true,     // instead of false
```

**Two chat panel patterns use this:**

1. **Right-sidebar panel (Section 13, recommended):** When chat opens, the window expands to `image_width + panel_width`. When chat closes, it shrinks back to image size. The IPC handler anchors to the bottom edge to prevent window jumping.

2. **(Legacy) Full overlay:** When chat opens → expand the window to a larger default size (e.g., 360×520). When chat closes → shrink back to character image dimensions.

The container element must also be resized to match the Electron window dimensions:

```js
// pet.js — container size must match window size
container.style.width = '360px';
container.style.height = '520px';
```

### 15. Hide/Show with Global Shortcut

Use Electron's `globalShortcut` API for a keyboard toggle:

```js
// main.js — register in app.whenReady
const { globalShortcut } = require('electron');
globalShortcut.register('CommandOrControl+Shift+H', () => {
  mainWindow.isVisible() ? mainWindow.hide() : mainWindow.show();
});

// Clean up on quit
app.on('will-quit', () => { globalShortcut.unregisterAll(); });
```

Add a menu item for hide too:

```js
{ label: '🫥 隐藏', click: () => mainWindow && mainWindow.hide() },
```

The system tray should have a "显示/隐藏" toggle for recovery.

### 16. Windows Startup Shortcut (.bat)

Create a batch file on the desktop for one-click launch:

```batch
@echo off
chcp 65001 >nul
cd /d "%~dp0ai-desktop-pet"
npm start
pause
```

Save as `启动桌宠.bat` on the Windows desktop. The `%~dp0` prefix means it works relative to the batch file's location — place the batch file next to the project folder.

### 17. Dynamic Window Position on Resize

When closed (no winpos.json yet), `center: true` gives a reasonable default. After the user drags the window, its position is persisted and restored on next launch:

```js
// main.js — drag-end saves position
ipcMain.on('drag-end', () => {
  dragState = null;
  saveWindowPos();
});
```

### 18. Emoji as Menu Visual Cues

Electron context menus support emoji in labels — use them as lightweight icons:

```js
{ label: '🎵 唱首歌吧', click: ... },
{ label: '😴 想休息了', click: ... },
{ label: '💬 聊聊天',   click: ... },
{ label: '🫥 隐藏',     click: ... },
```

This avoids the complexity of custom menu icons while providing clear visual affordances.

---

## Pitfalls & Debugging

### ⚠️ Electron binary download fails in China
- Use mirror: `$env:ELECTRON_MIRROR="https://npmmirror.com/mirrors/electron/"`
- Or manually download from `https://npmmirror.com/mirrors/electron/{version}/electron-v{version}-win32-x64.zip`
- `path.txt` in `node_modules/electron/` should contain ONLY `electron.exe` (no directory prefix, no trailing newline)
- Use `Set-Content -Path ... -Value "electron.exe" -NoNewline` on Windows to avoid `\r\n` corruption

### ⚠️ Chinese filename encoding
- Avoid Chinese characters in filenames for `file://` protocol — they can fail silently
- Rename to ASCII-safe names (e.g., `yaoguang.png` instead of `爻光.png`)

### ⚠️ CSP / file:// blocks local images
- Electron with `contextIsolation: true` often cannot render local images loaded via `<img src="...">` or `new Image()` — onload fires but nothing renders
- **Definitive fix:** read images in main process and send as base64 data URL via IPC (see Section 3)
- A secondary option is adding `img-src 'self' file: data:` to the CSP meta tag, but this is less reliable
- **Simplest approach during development:** remove the CSP meta tag entirely

### ⚠️ Speech bubble overlaps character
- Use `position: absolute; top: -80px` on the speech bubble to place it above the image
- Adjust value based on the character image's top margin
- For transparent bubbles: `background: transparent; text-shadow: 0 1px 4px rgba(0,0,0,0.4);`

### ⚠️ Right-sidebar chat panel timing
- `createChatPanel()` wraps existing DOM children into `#pet-area`. Call it **after** the image has loaded and dimensions are set (inside `img.onload`), or the container width/height will be wrong.
- The `container.style.display = 'flex'` is set once during `createChatPanel()` and persists for the session — this is fine since the panel is always created (hidden) after image load.

---

### 8. Optional: TTS Integration (GPT-SoVITS)

For voiced responses, call the GPT-SoVITS API after receiving an LLM reply:

```js
// pet.js — add after receiving chat response
const GPT_SOVITS_API = 'http://127.0.0.1:9880';

async function speakText(text) {
  try {
    await fetch(`${GPT_SOVITS_API}/set_gpt_weights?weight=1.2`);
    await fetch(`${GPT_SOVITS_API}/set_sovits_weights?weight=1.0`);
    await fetch(GPT_SOVITS_API, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, text_lang: 'zh' }),
    });
  } catch (e) {
    console.warn('TTS unavailable:', e.message);
  }
}
```

Keep TTS snippets short (1-2 sentences) for fast response. Long text blocks are best truncated or summarized before speaking.

---

## Character Prompt Template

The system prompt should establish:
- **Role**: "你是一个陪伴在主人身边的桌面宠物"
- **Name**: the character's name
- **Personality**:温柔、细腻、优雅
- **Voice**: warm, caring tone, occasional musical note emojis
- **Behavior**:关心主人的感受，简短自然，1-3句话

> \"你现在是一个陪伴在主人身边的桌面宠物。你的名字叫爻光。你的性格温柔、细腻而优雅，像一位知心的伙伴。用温暖、亲切的语气和主人交流，偶尔用 ♪ ♫ 这样的音符来表达心情。你不只是回答问题，更会关心主人的感受。每次回复保持简短自然，1-3句话就好。\"

---

## Supplementary: Canvas Chibi Character Rendering

For hand-drawn (non-image) desktop pets, use Canvas-based layered rendering. This pattern was absorbed from the `electron-transparent-window` skill and is documented in the reference file `references/canvas-chibi-character-patterns.md`.

### Layered Drawing Order

Each layer is an independent function called by `drawPet()`:

```
drawHairBack()     → Back hair (long blue-gradient waves via bezier curves)
drawBody()         → Torso + collar
drawDress()        → Skirt + lace hem + decorative notes + arms
drawHairFront()    → Bangs + side strands
drawHead()         → Head shape + blush (radial gradient circles)
drawFace()         → Eyes + eyebrows + mouth (varies by mood/action)
drawHairAccessory() → Hair ornament (star shape)
drawMusicalAura()  → Glow effect
```

### Eye Drawing (Key Expressiveness)

Use radial gradients for iris, nested ellipses for catchlights, and arc curves for closed/half-closed eyelids during blinking.

### Mood State Transitions

| mood | brow offset | mouth | eyes |
|------|-------------|-------|------|
| calm | normal | gentle smile arc | normal open |
| happy | raised (-5) | wider smile (1.2x) | normal + sparkle |
| sleepy | lowered (0) | slight smile (0.3x) | half-closed arcs |
| playful | normal | sly smirk (wide arc) | normal |

### Animation Loop

```js
function update() {
  state.breathPhase += 0.025;          // sin() for breathing motion
  updateBlink();                        // blink every 3-5s for 5 frames
  updateIdleSpeech();                   // random idle speech
  updateNotes();                        // floating note particles
  drawPet();                            // full redraw
  requestAnimationFrame(update);
}
```

See `references/canvas-chibi-character-patterns.md` for complete Canvas API usage patterns (quadraticCurveTo, gradients, animation state machine, floating note CSS keyframes).

---

## Supplementary: Architecting the Desktop Pet (Decision Trees)

Absorbed from `desktop-pets`. Choose one of three architecture directions up-front, as retrofitting changes mid-project often leaves inconsistent state across IPC, CSS, and preload.

### Pure Companion Mode (no chat)

- Character display, speech bubbles, right-click menu, animations
- **No** dialogue, **no** API integration
- Minimal project: `config.json` (name only), `main.js`, `preload.js`, `index.html`, `style.css`, `pet.js`, `assets/`

**When to choose**: User has no API key, doesn't need conversation, or wants a quiet desktop character.

### Chat — Overlay Panel (in-window)

- Chat panel as a full-screen overlay div inside the pet window
- Window expands from image size (e.g. 200×200) to 360×520 on chat open; shrinks back on close
- **Pro**: Single window, no second BrowserWindow to manage
- **Con**: Character image is hidden while chatting

### Chat — Separate Window (Desktop Bottom Bar)

- Second BrowserWindow at desktop bottom edge (340×52px transparent bar)
- Character stays fully visible; chat input is a thin bar at the screen bottom
- **Pro**: No character occlusion; clean UX
- **Con**: Two windows to manage, IPC relay between them needed

**See also**: `electron-desktop-apps` (general Electron patterns — binary install, multi-window, IPC relay) is documented as a separate companion skill.

---

## Reference Files

The following reference files have been consolidated under this umbrella:

| File | Source | Content |
|------|--------|---------|
| `references/canvas-chibi-character-patterns.md` | `electron-transparent-window` | Canvas-based hand-drawn chibi rendering (layered drawing, eye/face techniques, animation state machine, floating notes) |
| `references/desktop-pet-structure.md` | `electron-desktop-apps` | Project structure template, Canvas character layers table, mood system, speech bubble, note particles, mood quotes |
| `references/electron-binary-install.md` | `desktop-pets` | Electron binary installation in China — mirror config, manual download, path.txt write traps |
| `references/session-restore-and-sync.md` | `desktop-pets` | Cross-session project recovery via session_search, WSL↔Windows file sync, milestone backtracing |

# AI Desktop Pet — Project Reference

A frameless, transparent-window desktop companion built with Electron + Canvas.

## Project Structure

```
ai-desktop-pet/
├── package.json          ← electron devDependency, "start": "electron ."
├── main.js               ← Transparent window, drag IPC, context menu, tray
├── preload.js            ← contextBridge: drag, action, mood, speech IPC
└── renderer/
    ├── index.html        ← Canvas + speech bubble + note container
    ├── style.css         ← Transparent bg, bubble styling, note keyframes
    └── pet.js            ← Character drawing + interaction engine
```

## Window Properties
- `transparent: true`, `frame: false`, `alwaysOnTop: true`, `skipTaskbar: true`
- Manually dragged via IPC (`mousedown` → `drag-start`, `mousemove` → `drag-move`, `mouseup` → `drag-end`)
- No `-webkit-app-region: drag` — it suppresses canvas mouse events

## Character Drawing (Canvas)
Chibi anime character, ~200×300px within a 260×360 canvas:

| Layer | Function | Details |
|-------|----------|---------|
| Back hair | `drawHairBack()` | Long blue-gradient waves (bezier curves) |
| Body | `drawBody()` | White/blue gradient torso with collar |
| Dress | `drawDress()` | Multi-layer flowing skirt with lace hem |
| Front hair | `drawHairFront()` | Bangs + side strands |
| Head | `drawHead()` | Skin-toned ellipse with blush |
| Face | `drawFace()` | Big anime eyes (iris gradient + catchlights), eyebrows, smile |
| Accessory | `drawHairAccessory()` | Golden star hair clip |
| Aura | `drawMusicalAura()` | Faint radial glow |

## Animation Loop (requestAnimationFrame)
- **Breathing**: `state.breathPhase += 0.025` → `Math.sin * 2` vertical offset on all draw calls
- **Blinking**: Every 3-5s, close for 5 frames — draw arc lines instead of eyes
- **Mood states**:
  - `calm` — gentle smile, normal eyes
  - `happy` — bigger smile, brighter expression, sparkle in hands
  - `sleepy` — half-closed eyes, droopy brows
  - `playful` — sly smirk, raised brows

## Interaction System

| Event | Action |
|-------|--------|
| Left-click + drag | Move window (IPC) |
| Right-click | Context menu (IPC → Menu.buildFromTemplate) |
| Double-click | Wake from sleep / trigger happy mood + music notes |
| Right-click menu | Sing / Sleep / Talk / Change mood / Quit |

## Speech Bubble
- Absolutely positioned above character
- `visibility: hidden` / `.visible { opacity: 1; transform }` transition
- Auto-hide after configurable duration (default 4s)
- Idle auto-speech: random line from mood-appropriate quote bank every ~10-15s

## Note Particles
- DOM-based (not Canvas) for independent animation
- CSS keyframe: float upward + fade out over 2.2s
- Spawn rate varies by mood — happy/singing = more dense

## Mood Quotes
```js
const LINES = {
  calm:   ['安静的一天呢 ♪', '我在听风声……'],
  happy:  ['今天很开心 ✨', '心里开出了一朵花'],
  sleepy: ['有些困了……', '让我小憩一会儿'],
  playful:['♪～猜猜我在想什么？', '你认真的侧脸很好看'],
};
const SING_LYRICS = ['♪ 致晨晖与朝露……', '♪ 所有音符，都将交织成美好的乐谱'];
```

## Key Electron Version Note
When manually installing the binary:
- `node_modules/electron/dist/` contains the binary (`electron.exe`)
- `node_modules/electron/path.txt` must contain only `electron.exe` (NOT `dist/electron.exe`)
- Reason: `getElectronPath()` does `path.join(__dirname, 'dist', path.txt_content)`

## Variant: Image-Based Character (overrides Canvas drawing)
See `electron-transparent-window` skill → "用图片替代 Canvas 手绘角色" section.
- Place PNG in `renderer/assets/yaoguang.png` (ASCII filename only!)
- Canvas renders via `ctx.drawImage()` instead of layered drawing functions
- Window auto-resizes to image aspect ratio (capped at 320x500)
- CSP must include `img-src 'self' file: data:`

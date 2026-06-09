---
name: excalidraw
description: "Hand-drawn Excalidraw JSON diagrams (arch, flow, seq)."
version: 1.1.0
author: Hermes Agent
license: MIT
dependencies: []
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Excalidraw, Diagrams, Flowcharts, Architecture, Visualization, JSON, Enrichment, Decoration]
    related_skills: []

---

# Excalidraw Diagram Skill

Create diagrams by writing standard Excalidraw element JSON and saving as `.excalidraw` files. These files can be drag-and-dropped onto [excalidraw.com](https://excalidraw.com) for viewing and editing. No accounts, no API keys, no rendering libraries -- just JSON.

## When to use

Generate `.excalidraw` files for architecture diagrams, flowcharts, sequence diagrams, concept maps, and more. Files can be opened at excalidraw.com or uploaded for shareable links.

## Workflow

1. **Load this skill** (you already did)
2. **Write the elements JSON** -- an array of Excalidraw element objects
3. **Save the file** using `write_file` to create a `.excalidraw` file
4. **Optionally upload** for a shareable link using `scripts/upload.py` via `terminal`

### Saving a Diagram

Wrap your elements array in the standard `.excalidraw` envelope and save with `write_file`:

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "hermes-agent",
  "elements": [ ...your elements array here... ],
  "appState": {
    "viewBackgroundColor": "#ffffff"
  }
}
```

Save to any path, e.g. `~/diagrams/my_diagram.excalidraw`.

### Uploading for a Shareable Link

Run the upload script (located in this skill's `scripts/` directory) via terminal:

```bash
python skills/diagramming/excalidraw/scripts/upload.py ~/diagrams/my_diagram.excalidraw
```

This uploads to excalidraw.com (no account needed) and prints a shareable URL. Requires the `cryptography` pip package (`pip install cryptography`).

### Exporting to PNG/SVG

When the user asks to export an `.excalidraw` file to an image format (PNG, SVG) or a document format (PDF), use `@moona3k/excalidraw-export`:

```bash
# Export to PNG (default, scale 2x)
npx @moona3k/excalidraw-export diagram.excalidraw

# Export to SVG (vector, best for further processing)
npx @moona3k/excalidraw-export diagram.excalidraw --svg

# Export to high-resolution PNG (scale 3x = 3x the base resolution)
npx @moona3k/excalidraw-export diagram.excalidraw --scale 3
```

`npx` auto-installs the package; no prior installation needed.

### Converting to PDF

Two-step process: export to PNG first, then convert the PNG to PDF.

**Step 1 — Export to PNG:**

```bash
npx @moona3k/excalidraw-export diagram.excalidraw --scale 3 -o /tmp/diagram.png
```

**Step 2 — Convert to PDF using `img2pdf`:**

```bash
uv pip install img2pdf
uv run python3 -c "
import img2pdf
with open('/tmp/diagram.png', 'rb') as f:
    pdf_bytes = img2pdf.convert(f.read())
with open('diagram.pdf', 'wb') as f:
    f.write(pdf_bytes)
"
```

Pitfalls:
- **Do NOT use `ffmpeg`** for PNG→PDF conversion — ffmpeg cannot produce valid PDF from a single image (it errors with "Unable to choose an output format").
- **Use `uv run`** when inside an externally-managed uv-based Python environment (the system `python3` cannot `pip install` directly). `uv pip install` installs into the uv venv, and `uv run python3 -c` executes inside it.
- The exported PNG may include an alpha channel. `img2pdf` handles this automatically by generating a soft-mask (/SMask).
- `@moona3k/excalidraw-export` handles CJK text correctly in the rendered output, so no special font setup is needed.
- See `references/export-pdf.md` for complete example transcripts and edge cases.

---

## Element Format Reference

### Required Fields (all elements)
`type`, `id` (unique string), `x`, `y`, `width`, `height`

### Defaults (skip these -- they're applied automatically)
- `strokeColor`: `"#1e1e1e"`
- `backgroundColor`: `"transparent"`
- `fillStyle`: `"solid"`
- `strokeWidth`: `2`
- `roughness`: `1` (hand-drawn look)
- `opacity`: `100`

Canvas background is white.

### Element Types

**Rectangle**:
```json
{ "type": "rectangle", "id": "r1", "x": 100, "y": 100, "width": 200, "height": 100 }
```
- `roundness: { "type": 3 }` for rounded corners
- `backgroundColor: "#a5d8ff"`, `fillStyle: "solid"` for filled

**Ellipse**:
```json
{ "type": "ellipse", "id": "e1", "x": 100, "y": 100, "width": 150, "height": 150 }
```

**Diamond**:
```json
{ "type": "diamond", "id": "d1", "x": 100, "y": 100, "width": 150, "height": 150 }
```

**Labeled shape (container binding)** -- create a text element bound to the shape:

> **WARNING:** Do NOT use `"label": { "text": "..." }` on shapes. This is NOT a valid
> Excalidraw property and will be silently ignored, producing blank shapes. You MUST
> use the container binding approach below.

The shape needs `boundElements` listing the text, and the text needs `containerId` pointing back:
```json
{ "type": "rectangle", "id": "r1", "x": 100, "y": 100, "width": 200, "height": 80,
  "roundness": { "type": 3 }, "backgroundColor": "#a5d8ff", "fillStyle": "solid",
  "boundElements": [{ "id": "t_r1", "type": "text" }] },
{ "type": "text", "id": "t_r1", "x": 105, "y": 110, "width": 190, "height": 25,
  "text": "Hello", "fontSize": 20, "fontFamily": 1, "strokeColor": "#1e1e1e",
  "textAlign": "center", "verticalAlign": "middle",
  "containerId": "r1", "originalText": "Hello", "autoResize": true }
```
- Works on rectangle, ellipse, diamond
- Text is auto-centered by Excalidraw when `containerId` is set
- The text `x`/`y`/`width`/`height` are approximate -- Excalidraw recalculates them on load
- `originalText` should match `text`
- Always include `fontFamily: 1` (Virgil/hand-drawn font)

**Labeled arrow** -- same container binding approach:
```json
{ "type": "arrow", "id": "a1", "x": 300, "y": 150, "width": 200, "height": 0,
  "points": [[0,0],[200,0]], "endArrowhead": "arrow",
  "boundElements": [{ "id": "t_a1", "type": "text" }] },
{ "type": "text", "id": "t_a1", "x": 370, "y": 130, "width": 60, "height": 20,
  "text": "connects", "fontSize": 16, "fontFamily": 1, "strokeColor": "#1e1e1e",
  "textAlign": "center", "verticalAlign": "middle",
  "containerId": "a1", "originalText": "connects", "autoResize": true }
```

**Standalone text** (titles and annotations only -- no container):
```json
{ "type": "text", "id": "t1", "x": 150, "y": 138, "text": "Hello", "fontSize": 20,
  "fontFamily": 1, "strokeColor": "#1e1e1e", "originalText": "Hello", "autoResize": true }
```
- `x` is the LEFT edge. To center at position `cx`: `x = cx - (text.length * fontSize * 0.5) / 2`
- Do NOT rely on `textAlign` or `width` for positioning

**Arrow**:
```json
{ "type": "arrow", "id": "a1", "x": 300, "y": 150, "width": 200, "height": 0,
  "points": [[0,0],[200,0]], "endArrowhead": "arrow" }
```
- `points`: `[dx, dy]` offsets from element `x`, `y`
- `endArrowhead`: `null` | `"arrow"` | `"bar"` | `"dot"` | `"triangle"`
- `strokeStyle`: `"solid"` (default) | `"dashed"` | `"dotted"`

### Arrow Bindings (connect arrows to shapes)

```json
{
  "type": "arrow", "id": "a1", "x": 300, "y": 150, "width": 150, "height": 0,
  "points": [[0,0],[150,0]], "endArrowhead": "arrow",
  "startBinding": { "elementId": "r1", "fixedPoint": [1, 0.5] },
  "endBinding": { "elementId": "r2", "fixedPoint": [0, 0.5] }
}
```

`fixedPoint` coordinates: `top=[0.5,0]`, `bottom=[0.5,1]`, `left=[0,0.5]`, `right=[1,0.5]`

### Drawing Order (z-order)
- Array order = z-order (first = back, last = front)
- Emit progressively: background zones → shape → its bound text → its arrows → next shape
- BAD: all rectangles, then all texts, then all arrows
- GOOD: bg_zone → shape1 → text_for_shape1 → arrow1 → arrow_label_text → shape2 → text_for_shape2 → ...
- Always place the bound text element immediately after its container shape

### Sizing Guidelines

**Font sizes:**
- Minimum `fontSize`: **16** for body text, labels, descriptions
- Minimum `fontSize`: **20** for titles and headings
- Minimum `fontSize`: **14** for secondary annotations only (sparingly)
- NEVER use `fontSize` below 14

**Element sizes:**
- Minimum shape size: 120x60 for labeled rectangles/ellipses
- Leave 20-30px gaps between elements minimum
- Prefer fewer, larger elements over many tiny ones

### Color Palette

See `references/colors.md` for full color tables. Quick reference:

| Use | Fill Color | Hex |
|-----|-----------|-----|
| Primary / Input | Light Blue | `#a5d8ff` |
| Success / Output | Light Green | `#b2f2bb` |
| Warning / External | Light Orange | `#ffd8a8` |
| Processing / Special | Light Purple | `#d0bfff` |
| Error / Critical | Light Red | `#ffc9c9` |
| Notes / Decisions | Light Yellow | `#fff3bf` |
| Storage / Data | Light Teal | `#c3fae8` |

### Tips
- Use the color palette consistently across the diagram
- **Text contrast is CRITICAL** -- never use light gray on white backgrounds. Minimum text color on white: `#757575`
- Do NOT use emoji in text -- they don't render in Excalidraw's font
- For dark mode diagrams, see `references/dark-mode.md`
- For larger examples, see `references/examples.md`
- For enrichment patterns (decorative elements, backgrounds, film accents), see `references/enrichment-techniques.md`

---

## Batch/Programmatic Generation (Large Files)

For files with 50+ elements, hand-crafting JSON becomes impractical. Use Python to generate the file programmatically via `execute_code`.

### Workflow

```python
import json, random

# 1. Read existing file
with open("input.excalidraw") as f:
    data = json.load(f)

elements = data["elements"]

# 2. Define helper functions for each element type
def rect(x, y, w, h, stroke, fill, idx, sw=1, op=100, rough=1, locked=False):
    return {
        "id": f"r_{x}_{y}_{random.randint(0,99999)}",
        "type": "rectangle", "x": x, "y": y, "width": w, "height": h,
        "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "roughness": rough,
        "opacity": op, "strokeWidth": sw,
        "roundness": {"type": 3}, "version": 1, "versionNonce": 0,
        "index": idx, "isDeleted": False, "strokeStyle": "solid",
        "angle": 0, "seed": random.randint(1,99999),
        "groupIds": [], "frameId": None, "boundElements": [],
        "updated": 1780400000000, "link": None, "locked": locked
    }

def ellipse(x, y, w, h, stroke, fill, idx, op=100, sw=1, rough=1, locked=False):
    return {
        "id": f"e_{x}_{y}_{random.randint(0,99999)}",
        "type": "ellipse", "x": x, "y": y, "width": w, "height": h,
        "strokeColor": stroke, "backgroundColor": fill,
        "fillStyle": "solid", "roughness": rough,
        "opacity": op, "strokeWidth": sw,
        "roundness": None, "version": 1, "versionNonce": 0,
        "index": idx, "isDeleted": False, "strokeStyle": "solid",
        "angle": 0, "seed": random.randint(1,99999),
        "groupIds": [], "frameId": None, "boundElements": [],
        "updated": 1780400000000, "link": None, "locked": locked
    }

def line(x, y, points, stroke, idx, op=100, sw=1, rough=1, stroke_style="solid"):
    return {
        "id": f"l_{x}_{y}_{random.randint(0,99999)}",
        "type": "line", "x": x, "y": y,
        "width": max(abs(p[0]) for p in points),
        "height": max(abs(p[1]) for p in points),
        "strokeColor": stroke, "backgroundColor": "transparent",
        "fillStyle": "solid", "roughness": rough,
        "opacity": op, "strokeWidth": sw,
        "roundness": None, "version": 1, "versionNonce": 0,
        "index": idx, "isDeleted": False, "strokeStyle": stroke_style,
        "angle": 0, "seed": random.randint(1,99999),
        "groupIds": [], "frameId": None, "boundElements": [],
        "updated": 1780400000000, "link": None, "locked": False,
        "startBinding": None, "endBinding": None,
        "startArrowhead": None, "endArrowhead": None, "polygon": False,
        "points": points
    }

# 3. Add new elements
new_el = list(elements)
cur_idx = "b0m"  # start after highest original index

def next_idx():
    global cur_idx
    rev = cur_idx[::-1]
    for i, c in enumerate(rev):
        if c.isalpha():
            if c == 'z': new_c = 'A'
            elif c == 'Z': new_c = 'a'
            else: new_c = chr(ord(c)+1)
            cur_idx = cur_idx[:len(cur_idx)-1-i] + new_c + cur_idx[len(cur_idx)-i:]
            break
    return cur_idx

new_el.append(ellipse(100, 100, 20, 20, "#e03131", "#ff8787", next_idx()))

# 4. Sort by index and write
def idx_sort_key(e):
    s = e.get("index", "a0")
    return [((2, int(c)) if c.isdigit() else (1, ord(c))) for c in s]

new_el.sort(key=idx_sort_key)
data["elements"] = new_el

with open("output.excalidraw", "w") as f:
    json.dump(data, f, ensure_ascii=False)
```

### Important: Minification
Excalidraw.com accepts both pretty-printed and minified JSON. Use `json.dump(data, f, ensure_ascii=False)` (no indent) for files under 5MB that will be drag-and-dropped.

### Pitfall: CJK Text Renders Invisible

When generating Excalidraw text elements with CJK (Chinese/Japanese/Korean) content, setting `"width": 0, "height": 0` with `"autoResize": true` can cause the text to render completely invisible in Excalidraw. The element exists in the JSON but shows as a zero-size invisible box.

**Required workaround**: Always provide initial width/height estimates per character type:

```python
def est_w(text, sz):
    """Estimate width for CJK text, per-character"""
    lines = text.split('\n')
    max_w = 0
    for line in lines:
        w = 0
        for ch in line:
            if '\u4e00' <= ch <= '\u9fff' or '\u3000' <= ch <= '\u303f':
                w += sz * 1.0       # CJK char
            elif ord(ch) > 0x2000:
                w += sz * 1.15      # Emoji
            else:
                w += sz * 0.55      # Latin/numeric
        max_w = max(max_w, w)
    return max_w + 4

def est_h(text, sz):
    return sz * 1.25 * (text.count('\n') + 1) + 4
```

**Required fields on CJK text elements** — these are NOT optional:
- `fontFamily: 1` (Virgil/hand-drawn; fontFamily=5 may suppress CJK rendering)
- `roughness: 1` (0 suppresses rendering on some platforms)
- `"originalText"` must match `"text"`
- Do NOT set width/height to 0 for multi-character CJK strings
- Always set `"autoResize": true` alongside non-zero width/height (Excalidraw recalculates but needs the initial value for layout)
- `strokeWidth` must be at least 1 (2 for bold); 0 produces invisible text

**Good:**
```json
{ "type": "text", "width": 320, "height": 22, "autoResize": true,
  "fontFamily": 1, "roughness": 1, "strokeWidth": 1,
  "text": "碎片化镜头重构", "originalText": "碎片化镜头重构" }
```

**Bad (invisible text):**
```json
{ "type": "text", "width": 0, "height": 0, "autoResize": true,
  "fontFamily": 5, "roughness": 0, "strokeWidth": 0,
  "text": "碎片化镜头重构", "originalText": "碎片化镜头重构" }
```

### Pitfall: Chinese Text in Python Strings

Chinese double quotation marks (\u201c \u201d) are visually similar to ASCII `"` but are different characters. Some editors may convert them to ASCII `"` during copy-paste, breaking the Python string delimiter:

```python
# BROKEN - ASCII quotes inside double-quoted string:
# text = "川渝是"四大天王"之首"

# GOOD - use Unicode escapes:
text = "\u5ddd\u6e1d\u662f\u300c\u56db\u5927\u5929\u738b\u300d\u4e4b\u9996"

# ALSO GOOD - single-quote delimiter:
text = '川渝是\u300c四大天王\u300d之首'

# ALSO GOOD - use angle brackets \u300c\u300d for Chinese quotes:
text = "川渝是「四大天王」之首"
```

Prevention strategies:
- **Best**: Use explicit Unicode escapes (`\u5ddd`) for all Chinese characters in Python scripts. Reliable but harder to read.
- **Good**: Use `\u300c` and `\u300d` (CJK angle brackets) instead of Chinese double quotes. Visually distinct, avoids parser ambiguity.
- **Good**: Use single-quote (`'...'`) delimited Python strings when the text contains any internal `"` character.
- **To debug**: `hex(ord(c))` — if you see `0x22` (ASCII `"`) where you expected CJK quotation marks, copy-paste has converted them.

---

## Index/Z-Order Management

Excalidraw renders elements in array order (first = back, last = front), but it uses a string-based `index` field for sorting within the editor.

- **Default indices** follow the pattern `"a0"`, `"a1"`, ..., `"a9"`, `"aA"`, `"aB"`, ..., `"aZ"`, `"b0"`, ...
- **Negative/prefix indices** like `"a-1"`, `"a-99"` sort BEFORE `"a0"` — use these to place background elements behind everything
- **Unused index space**: `"a0"` through `"aZ"` gives ~62 slots per letter. Beyond that, roll into `"b0"`, `"b1"`, etc.
- **Sort key function for Python**:
  ```python
  def idx_sort_key(e):
      s = e.get("index", "a0")
      return [((2, int(c)) if c.isdigit() else (1, ord(c))) for c in s]
  ```
- **Always sort** the array by index after adding elements to maintain correct z-order

---

## Decorative & Enrichment Techniques

When the goal is to add visual richness to an existing diagram without changing text/content:

### Backgrounds

**Gradient backgrounds** — use overlapping horizontal rectangles with low opacity:

```python
colors = ["#D9686C", "#DE7578", "#E38686", "#E89996", "#ECABA8"]
strip_h = canvas_height // len(colors)
for i, color in enumerate(colors):
    elements.append({
        "type": "rectangle",
        "x": 0, "y": i * strip_h,
        "width": canvas_width, "height": strip_h + 2,
        "strokeColor": color, "backgroundColor": color,
        "opacity": 20,          # keep subtle so content is legible
        "strokeWidth": 0,       # no border
        "index": f"a-{99-i}",   # behind everything (negative prefix)
        "locked": True,         # don't interfere with selection
        # ... standard fields
    })
```

**Vignette/edge darkening** — 4 thin rectangles around canvas edges (opacity 12-20%).

**Canvas background color** is set via `data["appState"]["viewBackgroundColor"]`.

### Thematic Decorative Elements

| Element | Technique | Implementation |
|---------|-----------|---------------|
| Film sprocket holes | Small rectangles along top/bottom edges | `rect()` spaced evenly |
| Camera lens | Concentric ellipses | `ellipse()` nested |
| Fragmentation shards | Small oddly-sized shapes scattered around | `rect()` with random sizes |
| Motion trails | Dashed/dotted curves | `line()` with `strokeStyle: "dashed"` |
| Color temperature bars | Horizontal color strips | `rect()` progressive colors |
| Corner brackets | L-shaped lines at corners | `line()` in L shape |

### Scatter/Fill Patterns

For scattered elements (herbs, sparks, droplets, steam):

```python
for i in range(N):
    sx = origin_x + random.randint(0, width)
    sy = origin_y + random.randint(0, height)
    sr = 2 + random.random() * 4
    colors = ["#ff6b6b", "#ff8787", "#e03131"]
    c = random.choice(colors)
    elements.append(ellipse(sx, sy, sr*2, sr*2, c, c, next_idx(), random.randint(50,80)))
```

Zone the scatter area to avoid overlapping with text.

### Embedded Background Images (PNG/JPG)

Instead of simulating a gradient with rectangles, embed an actual image as a background layer. See `references/image-backgrounds.md` for the full pipeline: Pillow generation (camera apertures, film grain, light flares, geometric shards, culinary motifs, vignette) → base64 encoding → Excalidraw embedding.

### Locking

Set `"locked": True` on background/decorative elements so they don't interfere with user selection. Do NOT lock interactive elements (shapes the user needs to move/edit).

### Common Decorative Motifs

| Motif | Technique | Opacity |
|-------|-----------|---------|
| Steam | Curved lines, roughness=2, low opacity | 25-45% |
| Fire/Flames | Overlapping ellipses, warm colors, roughness=2 | 65-75% |
| Sparks | Tiny circles, warm fill | 50-65% |
| Droplets/Sauce | Small ellipses, varying sizes | 50-80% |
| Chopped ingredients | Tiny ellipses, scattered in zone | 50-80% |
| Motion lines | Dashed curves | 40-60% |
| Warm glow | Large circles, pastel fill, very low opacity | 20-35% |

---

## Modifying Existing Files

Workflow for enriching an existing `.excalidraw` file without altering content:

1. **Read** the file with `json.load()`
2. **Identify** existing elements by their `id` field. Do NOT modify any element whose `type` is `"text"`
3. **Track** existing indices to find the highest one before adding new elements
4. **Build** new decorative elements using the helper functions above
5. **Append** new elements (prepend for background items using negative indices)
6. **Sort** by index
7. **Write** to a NEW filename (e.g. `pre-enhanced.excalidraw`) so the original is preserved

### Canvas Sizing

The canvas auto-sizes based on element extents — there is no explicit width/height property. If adding border decorations, ensure they're within existing element bounds or expand by adding edge elements.

### Keeping Text Untouched

Never modify these fields on text elements:
- `text` / `originalText`
- `x`, `y` (position)
- `fontSize`, `fontFamily`
- `strokeColor` (on text)

When in doubt, only ADD new elements — never edit existing ones.

### Companion/Explanatory File Pattern

When a user wants a separate analytical companion (解说/report) file alongside an existing diagram:

1. Create a **new file** with a larger canvas (e.g. 1400x1000) for presentation density
2. Use a **bright, clean layout** — white/cream base, saturated accent colors, clear section headers
3. Structure as **cards**: overview cards → per-element analysis grid → narrative arc → conclusion
4. Each analysis card can include: title, color swatch, category badge, cultural/textual analysis, and meaning/function
5. Use color-coded sections (accent bars, badges) so each card is scannable at a glance
6. Keep the original diagram's color scheme for consistency across files
7. Add a bright decorative top header bar with title + report badge

Typical layout for a 6-element analysis report:
- Row 1: Header (title + subtitle)
- Row 2: Two overview cards side-by-side (concept + context)
- Row 3-4: 3x2 grid of analysis cards (200h each)
- Row 5: Narrative arc timeline with color-coded dots
- Row 6: Conclusion with 3 insight cards

Generate via Python for files with 50+ elements — see the Batch/Programmatic Generation section above.

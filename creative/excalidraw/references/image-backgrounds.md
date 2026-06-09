# Excalidraw Background Image Generation

Techniques for generating and embedding thematic background images in Excalidraw diagrams. Covers the full pipeline: generation → encoding → embedding.

## When to Use

- User specifically requests a background **image** (not gradient simulation via rectangles)
- Need rich multi-layer visuals: film grain, camera symbols, geometric patterns, light flares
- The diagram theme has specific visual motifs that can't be expressed with Excalidraw primitives alone

## Overview

Replace the gradient-rectangle approach with an actual bitmap image embedded in the JSON:

```
GENERATE → BASE64 → FILES ENTRY → IMAGE ELEMENT → SORT TO BACK
```

## Tool Setup

### Option A: Pillow (Python, rich graphics)

```bash
uv venv && source .venv/bin/activate && uv pip install Pillow
```

Run scripts via `.venv/bin/python script.py` (not the system python, which is uv-managed).

### Option B: ffmpeg (simple gradients, no Python needed)

```bash
# Basic vertical gradient
ffmpeg -f lavfi -i "gradients=s=1200x620:c0=#D9686C:c1=#F2C4B8:x0=0:x1=0:y0=0:y1=620" \
  -frames:v 1 -update 1 bg.png -y

# With vignette overlay
ffmpeg -f lavfi -i "gradients=s=1200x620:c0=#D9686C:c1=#F2C4B8:x0=0:x1=0:y0=0:y1=620" \
  -f lavfi -i "color=c=black@0.4:s=1200x620,format=rgba,gblur=sigma=50" \
  -filter_complex "[0][1]overlay=x=-100:y=-100:format=auto,crop=1200:620:100:100[v]" \
  -map "[v]" -frames:v 1 -update 1 bg.png -y
```

## Pillow Multi-Layer Background Recipe

For thematic backgrounds with multiple visual layers, use this approach:

```python
from PIL import Image, ImageDraw, ImageFilter
import math, random

W, H = 1200, 620
img = Image.new("RGBA", (W, H), (0,0,0,0))
draw = ImageDraw.Draw(img)

# 1. Gradient base (per-pixel for smoothness)
for y in range(H):
    t = y / H
    r = int(0xD9 * (1-t) + 0xF2 * t)
    g = int(0x68 * (1-t) + 0xC4 * t)
    b = int(0x6C * (1-t) + 0xB8 * t)
    draw.line([(0, y), (W-1, y)], fill=(r, g, b, 255))

# 2. Vignette
vign = Image.new("RGBA", (W, H), (0,0,0,0))
vdraw = ImageDraw.Draw(vign)
for y in range(H):
    for x in range(W):
        dx = (x - W/2) / (W/2)
        dy = (y - H/2) / (H/2)
        d = math.sqrt(dx*dx + dy*dy)
        if d > 0.6:
            alpha = int(min(80, (d-0.6) * 200))
            vdraw.point((x, y), fill=(0, 0, 0, alpha))
vign = vign.filter(ImageFilter.GaussianBlur(radius=40))
img = Image.alpha_composite(img, vign)

# 3. Film grain (8K random points)
grain = Image.new("RGBA", (W, H), (0,0,0,0))
gdraw = ImageDraw.Draw(grain)
for _ in range(8000):
    x = random.randint(0, W-1)
    y = random.randint(0, H-1)
    v = random.randint(10, 40)
    gdraw.point((x, y), fill=(v, v//2, v//3, random.randint(8, 25)))
grain = grain.filter(ImageFilter.GaussianBlur(radius=0.8))
img = Image.alpha_composite(img, grain)

# 4. Thematic elements (examples)
# Camera aperture: 6 overlapping triangles forming a polygon
pts = []
for i in range(6):
    angle = math.pi/2 + i * math.pi/3
    pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
overlay = Image.new("RGBA", (W, H), (0,0,0,0))
odraw = ImageDraw.Draw(overlay)
for i in range(6):
    odraw.polygon([pts[i], pts[(i+1)%6], pts[(i+3)%6]], fill=(*color, alpha//3))
overlay = overlay.filter(ImageFilter.GaussianBlur(radius=2))
img.paste(overlay, (0,0), overlay)

# 5. Light leaks / lens flares
flare = Image.new("RGBA", (W, H), (0,0,0,0))
fldraw = ImageDraw.Draw(flare)
fldraw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=(255, 220, 180, 30))
flare = flare.filter(ImageFilter.GaussianBlur(radius=30))
img = Image.alpha_composite(img, flare)

# 6. Fragmented shards (triangles scattered)
for _ in range(35):
    x, y = random.randint(30, W-30), random.randint(30, H-30)
    angle = random.random() * math.pi
    pts = [(x, y),
           (x + s*math.cos(angle), y + s*math.sin(angle)),
           (x + s*math.cos(angle+math.pi/2.5), y + s*math.sin(angle+math.pi/2.5))]
    shdraw.polygon(pts, fill=(220, 130, 130, 20))
    shdraw.line([pts[0], pts[1], pts[2], pts[0]], fill=(220, 130, 130, 30), width=1)

# 7. Culinary/tool lines (chopsticks, steam curves)
for i in range(8):
    x1, y1 = random.randint(50, 150), random.randint(50, 100)
    x2, y2 = x1 + random.randint(80, 200), y1 + random.randint(30, 80)
    cldraw.line([(x1, y1), (x2, y2)], fill=(180, 130, 110, 15), width=1)

# 8. Corner L-brackets
for cx, cy, dx, dy in [(20,20,1,1),(1180,20,-1,1),(20,600,1,-1),(1180,600,-1,-1)]:
    codraw.line([(cx, cy), (cx + 30*dx, cy)], fill=(180, 130, 110, 20), width=2)
    codraw.line([(cx, cy), (cx, cy + 30*dy)], fill=(180, 130, 110, 20), width=2)

img.save("bg.png", "PNG")
```

## Background Variant: Presentation/Report Style

For bright, clean backgrounds used in analytical reports or printed presentations (not decorative mood boards):

```python
from PIL import Image, ImageDraw, ImageFilter

W, H = 1400, 1000
img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
draw = ImageDraw.Draw(img)

# 1. Base: warm white to very light cream vertical gradient
for y in range(H):
    t = y / H
    r = int(252 - t * 20)
    g = int(249 - t * 15)
    b = int(243 - t * 10)
    draw.line([(0, y), (W-1, y)], fill=(r, g, b, 255))

# 2. Top accent bar (matches report header color)
for x in range(W):
    t = x / W
    r = int(0xD9 * (1-t) + 0xF7 * t)
    g = int(0x68 * (1-t) + 0x6A * t)
    b = int(0x6C * (1-t) + 0xB0 * t)
    draw.line([(x, 0), (x, 5)], fill=(r, g, b, 255))

# 3. Bottom accent bar (gradient reverse)
for x in range(W):
    t = x / W
    r = int(0x67 * (1-t) + 0xD9 * t)
    g = int(0x41 * (1-t) + 0x68 * t)
    b = int(0xD9 * (1-t) + 0x6C * t)
    draw.line([(x, H-4), (x, H)], fill=(r, g, b, 200))

# 4. Subtle dot grid
for x in range(50, W, 100):
    for y in range(50, H, 100):
        draw.ellipse([x-1, y-1, x+1, y+1], fill=(220, 210, 200, 12))

# 5. Corner L-brackets
for cx, cy, dx, dy in [(12,12,1,1),(W-12,12,-1,1),(12,H-12,1,-1),(W-12,H-12,-1,-1)]:
    draw.line([(cx, cy), (cx+22*dx, cy)], fill=(200, 150, 140, 35), width=2)
    draw.line([(cx, cy), (cx, cy+16*dy)], fill=(200, 150, 140, 35), width=2)

# 6. Soft top-center glow
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gdraw = ImageDraw.Draw(glow)
gdraw.ellipse([W//2-250, -120, W//2+250, 220], fill=(255, 230, 200, 22))
glow = glow.filter(ImageFilter.GaussianBlur(radius=45))
img = Image.alpha_composite(img, glow)

img.save("report_bg.png", "PNG", optimize=True)
```

Key differences from the moody variant:
- Base is near-white (255,249,243) instead of coral — higher contrast for text readability
- Accents are thin bars at top/bottom edges only, not full-canvas tinting
- No aperture symbols, film grain, or shards (distracting in a report/analysis context)
- Minimal decorative layers keep focus on foreground analytical content
- Larger canvas (1400x1000 vs 1200x620) for content-rich report layouts
- optimize=True for smaller embedded file size

## Common Thematic Motifs

| Motif | Technique | Opacity | Purpose |
|-------|-----------|---------|---------|
| Camera aperture | 6 overlapping triangles rotated 60 deg | 10-35% | "镜头" lens/film theme |
| Film sprockets | Small rectangles along edges | 15-25% | Cinema/celluloid feel |
| Triangular shards | Random polygon scatter | 15-20% | "碎片化" fragmentation |
| Light flares | Large blurred circles | 15-30% | Lens flare warmth |
| Film grain | Random points + blur | 8-25 | Analog texture |
| Chopstick/culinary | Diagonal thin lines | 10-15% | Food theme subtext |
| Corner brackets | L-shape lines at 4 corners | 15-25% | Viewfinder framing |

## Embedding into Excalidraw JSON

```python
import json, base64, time

with open("bg.png", "rb") as f:
    png_data = f.read()

b64 = base64.b64encode(png_data).decode()
data_url = f"data:image/png;base64,{b64}"

data["files"]["bg_main"] = {
    "mimeType": "image/png",
    "dataURL": data_url,
    "created": int(time.time() * 1000),
    "lastRetrieved": int(time.time() * 1000)
}

# Remove any old gradient-rectangle backgrounds first
data["elements"] = [el for el in data["elements"]
    if not (el.get("index","").startswith("a-") and "bg_" in el.get("id",""))]

# Prepend image element at index "a-999"
img_el = {
    "id": "bg_main_image",
    "type": "image",
    "x": 0, "y": 0, "width": 1200, "height": 620,
    "opacity": 100, "strokeWidth": 0,
    "index": "a-999", "locked": True,
    "fileId": "bg_main", "status": "saved", "scale": [1, 1],
    "strokeColor": "transparent", "backgroundColor": "transparent",
    # ... standard fields
}
data["elements"].insert(0, img_el)

# Reset viewBackgroundColor to avoid mismatch with image edges
data["appState"]["viewBackgroundColor"] = "#faf5f0"

with open("output.excalidraw", "w") as f:
    json.dump(data, f, ensure_ascii=False)
```

## Pitfalls

- **Pillow unavailable in execute_code sandbox**: Write the script to a .py file and run via terminal() using the venv's Python. The system Python is uv-managed and rejects pip install --system. Workflow: uv venv (once), uv pip install Pillow, then run scripts with: /path/to/.venv/bin/python script.py
- **PNG too large**: 300KB PNG to ~400KB base64 in JSON. Use moderate dimensions (1200x620 is fine). 8-bit RGBA is sufficient.
- **Image appears black in Excalidraw**: Make sure the image has RGBA mode (not RGB) — alpha channel is required for proper compositing. Or set viewBackgroundColor to the background edge color.
- **Image element not showing**: Check that fileId in the element matches the key in data["files"]. Also confirm the element has "status": "saved" and "scale": [1, 1].
- **Image behind canvas background**: The image renders ON TOP of viewBackgroundColor. If the image covers the entire canvas, set viewBackgroundColor to match its edges. If it has transparency, set it to transparent or a matching color.
- **Chinese text breaks Python string syntax**: Chinese double quotation marks (\u201c \u201d) are visually similar to ASCII " but different characters. Some editors may convert them to ASCII " during copy-paste, breaking the Python string. Prevention:
  - Best: Use explicit Unicode escapes in the script: \u5ddd\u6e1d instead of 川渝
  - Good: Use single-quote delimited Python strings: 'text with "quotes"'
  - Also good: Replace internal quotes with Chinese angle brackets \u300c\u300d
  - To debug: hex(ord(c)) — if you see 0x22 where you expected CJK marks, copy-paste converted them
- **Chinese text renders as boxes in generated PNG**: Pillow's default font lacks CJK glyphs. Never render Chinese text on background images with Pillow — use Excalidraw text elements instead for CJK.

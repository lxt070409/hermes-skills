# Programmatic Infographic Generation (PIL Fallback)

When `image_generate` is unavailable, use Python PIL/Pillow to render infographics directly. This reference covers three common style paths with concrete recipes.

## 1. Preparing the Environment

### Install Pillow
```bash
pip install Pillow matplotlib
```

### Chinese Font Setup (WSL/Linux)
Windows fonts are available under `/mnt/c/Windows/Fonts/`. The most reliable Chinese font for rendering:

```bash
mkdir -p ~/.fonts
cp /mnt/c/Windows/Fonts/msyh.ttc ~/.fonts/    # Microsoft YaHei
cp /mnt/c/Windows/Fonts/msyhbd.ttc ~/.fonts/  # Microsoft YaHei Bold
cp /mnt/c/Windows/Fonts/simsun.ttc ~/.fonts/  # SimSun (serif)
cp /mnt/c/Windows/Fonts/simhei.ttf ~/.fonts/  # SimHei (sans-serif)
fc-cache -f ~/.fonts/
```

To verify a font renders Chinese:
```python
from PIL import ImageFont
font = ImageFont.truetype("/home/lu/.fonts/msyh.ttc", 28)
print(font.getbbox("汉字测试"))
```

### Font Discovery Order
1. `~/.fonts/msyh.ttc` — Microsoft YaHei (best for hand-drawn/infographic styles)
2. `~/.fonts/simhei.ttf` — SimHei bold sans-serif (good for pixel fonts)
3. `/usr/share/fonts/` — system fonts, unlikely to have CJK in WSL
4. Fallback: use bitmap approximations if no font found

## 2. Style-Specific Recipes

### A. bento-grid + hand-drawn-edu

Best for: academic infographics with macaron pastel cards, hand-drawn wobble.

**Canvas setup** (1920×1080, 16:9):
```python
from PIL import Image, ImageDraw
W, H = 1920, 1080
img = Image.new("RGBA", (W, H), (245, 240, 232, 255))  # warm cream #F5F0E8
draw = ImageDraw.Draw(img)
```

**Paper grain texture** (adds hand-crafted feel):
```python
import random
for _ in range(30000):
    x = random.randint(0, W-1)
    y = random.randint(0, H-1)
    v = random.randint(40, 60)
    img.putpixel((x, y), (245-v, 240-v, 232-v, 30))
```

**Macaron card colors** (from style definition):
```python
MACARON = {
    "peach":  (255, 213, 194),  # #FFD5C2
    "blue":   (168, 216, 234),  # #A8D8EA
    "mint":   (181, 229, 207),  # #B5E5CF
    "yellow": (255, 243, 191),  # #FFF3BF
    "coral":  (255, 216, 168),  # #FFD8A8
    "lavender": (213, 198, 224), # #D5C6E0
}
```

**Rounded card with wobble** (hand-drawn feel at pixel level):
```python
def wobbly_rect(draw, x, y, w, h, color, wobble=3, radius=20):
    # Draw with PIL rounded rectangle, then overlay slight noise on edges
    draw.rounded_rectangle([x, y, x+w, y+h], radius=radius, fill=color, outline=None)
    # Add hand-drawn wobble: small dots/scratches along edges
    for _ in range(w * h // 100):
        px = x + random.randint(-wobble, w+wobble)
        py = y + random.randint(-wobble, h+wobble)
        if x-wobble <= px <= x+w+wobble and y-wobble <= py <= y+h+wobble:
            v = random.randint(10, 30)
            draw.point((px, py), fill=(v, v, v, 20))
```

**Chinese text rendering**:
```python
from PIL import ImageFont
font_title = ImageFont.truetype("/home/lu/.fonts/msyhbd.ttc", 36)
font_body  = ImageFont.truetype("/home/lu/.fonts/msyh.ttc", 22)
font_label = ImageFont.truetype("/home/lu/.fonts/msyh.ttc", 18)

draw.text((x, y), "微距特写 · 川渝辣椒红油", font=font_title, fill=(45, 45, 45))
draw.text((x, y+50), "感官放大 · 注意力抓取", font=font_label, fill=(107, 107, 107))
```

**Grid layout** (bento-box with 2×3 asymmetric cells):
```python
# 6 cells: positions calculated from structured content
CELLS = [
    # (x, y, w, h, color_key)  — asymmetric sizes
    (60,  120, 540, 350, "peach"),
    (630, 120, 580, 350, "blue"),
    (60,  500, 540, 350, "mint"),
    (630, 500, 580, 350, "yellow"),
    (60,  880, 540, 350, "coral"),
    (630, 880, 580, 350, "lavender"),
]
```

**Narrative arc bottom bar**:
```python
# Color spectrum bar
colors_arc = [(220,50,50), (168,216,234), (130,190,150), (255,210,120), (255,160,100), (180,150,200)]
bar_y = 980
bar_h = 60
for i, c in enumerate(colors_arc):
    x0 = 120 + i * 280
    draw.rectangle([x0, bar_y, x0+280, bar_y+bar_h], fill=c)

# Wavy connection lines between arc points
for i in range(5):
    x1, x2 = 120 + (i+1)*280, 120 + (i+2)*280
    mid_x = (x1 + x2) // 2
    mid_y = bar_y + bar_h // 2 + random.randint(-8, 8)
    draw.line([(x1, bar_y+bar_h//2+3), (mid_x, mid_y), (x2, bar_y+bar_h//2+3)],
              fill=(107, 107, 107), width=2)
```

**Decorative elements** (stars, arrows):
```python
def draw_star(draw, cx, cy, r=6, fill=(255, 200, 100)):
    pts = []
    for i in range(10):
        angle = math.radians(i * 36 - 90)
        radius = r if i % 2 == 0 else r // 2
        pts.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    draw.polygon(pts, fill=fill)
```

### B. pixel-art comic-strip

Best for: retro 8-bit style storyboards, narrative sequences.

**Core technique**: render at low resolution then scale up with NEAREST neighbor:
```python
# 1. Define low-res canvas (e.g. 240×135 for a 1920×1080 output at 8x)
W_low, H_low = 240, 135
canvas_low = Image.new("RGBA", (W_low, H_low), (15, 15, 40, 255))
draw_low = ImageDraw.Draw(canvas_low)

# 2. Draw pixel blocks manually
def pixel_block(draw, x, y, w, h, color):
    draw.rectangle([x, y, x+w, y+h], fill=color)

# 3. Scale up
SCALE = 8
canvas = canvas_low.resize((W_low * SCALE, H_low * SCALE), Image.NEAREST)
```

**CRT scanline overlay**:
```python
pixels = canvas.load()
for y in range(canvas.height):
    if y % (SCALE * 2) == 0:  # every 16px at 8x scale
        for x in range(canvas.width):
            r, g, b, a = pixels[x, y]
            pixels[x, y] = (r//2, g//2, b//2, a)
```

**NES-limited palette dithering**:
```python
NES_PALETTE = [(0,0,0), (255,255,255), (230,50,50), (50,180,80),
               (50,100,220), (255,200,80), (255,140,60), (200,100,200),
               (100,100,100), (180,180,180)]
def quantize_to_nes(color):
    return min(NES_PALETTE, key=lambda c: sum((a-b)**2 for a,b in zip(color, c)))
```

**Panel structure** (2 rows × 3 columns):
```python
PANEL_W, PANEL_H = 70, 55  # at low-res
GAP = 4
PANELS = [
    (10, 10,   "red"),     # 川渝
    (84, 10,   "blue"),    # 广府
    (158, 10,  "green"),   # 淮扬
    (10, 69,   "yellow"),  # 兰州
    (84, 69,   "orange"),  # 市井
    (158, 69,  "purple"),  # 团圆
]
```

**Text in pixel art** (pixel font via PIL):
```python
# Use small font size at low-res, scale up with image
font_pixel = ImageFont.truetype("/home/lu/.fonts/msyh.ttc", 6)
draw_low.text((12, 64), "01", font=font_pixel, fill=(255,255,255))
```

Or better: draw large then downsample for pixelated text:
```python
# Render text at high res, then downscale
text_img = Image.new("RGBA", (160, 20), (0,0,0,0))
text_draw = ImageDraw.Draw(text_img)
text_draw.text((0,0), "川渝·辣椒红油", font=font_title, fill=(255,255,255))
text_img = text_img.resize((40, 5), Image.LANCZOS).resize((160, 20), Image.NEAREST)
```

### C. procedural pixel-art from full-size PIL

Alternative: draw fine details at final resolution, then apply posterize + palette quantization:

```python
def posterize(img, bits=4):
    return img.point(lambda x: (x >> (8-bits)) << (8-bits))

def flatten_palette(img, palette_colors):
    pal_img = Image.new("P", (1, 1))
    flat = [c for color in palette_colors for c in color] + [0]*(768-len(palette_colors)*3)
    pal_img.putpalette(flat)
    return img.quantize(palette=pal_img, dither=Image.Dither.FLOYDSTEINBERG).convert("RGBA")
```

## 3. Layout Mapping Guide

| Layout Style | PIL Technique |
|---|---|
| bento-grid | Rounded rectangles at computed x,y with varied sizes |
| comic-strip | Equal-sized panels in row-major grid with borders |
| pixel-art | Low-res canvas + NEAREST upscale, NES palette |
| ikea-manual | Simple line art with minimal colors, step numbers |
| hub-spoke | Central ellipse + radiating text labels + connecting lines |
| linear-progression | Horizontal/vertical arrow flow with numbered cards |

## 4. Common Pitfalls

- **Missing CJK fonts**: PIL's default font doesn't support Chinese. Always copy from Windows host first. Test with `font.getbbox("测试")` — if it returns the same as "aa", the font doesn't have CJK glyphs.
- **文本溢出**: Chinese text is wider than English. Calculate text width with `font.getbbox(text)[2]` and wrap at ~20 chars for labels.
- **PIL vs RGBA**: Use `Image.new("RGBA", ...)` not `"RGB"` — you'll need alpha for overlays, scanlines, and compositing. Convert to `"RGB"` only at final save.
- **matplotlib as alternative**: For complex text layout, use matplotlib's `figtext` with `fontproperties`. Matplotlib handles CJK text wrapping better than PIL:
  ```python
  import matplotlib.pyplot as plt
  from matplotlib.font_manager import FontProperties
  fp = FontProperties(fname="/home/lu/.fonts/msyh.ttc")
  fig, ax = plt.subplots(figsize=(16, 9), dpi=120)
  ax.text(0.5, 0.5, "中文文本", fontproperties=fp, fontsize=24, ha="center")
  plt.savefig("output.png", dpi=120, bbox_inches="tight")
  ```
- **Generating images via subagent**: If using `delegate_task` to generate programmatic infographics, pass the full structured content, style definition, and font path in the `context` field. The subagent has no memory of your font setup.

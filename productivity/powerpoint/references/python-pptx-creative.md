# python-pptx: Creative Programmatic PPT

## When to Use

Create visually rich, non-template PPTs programmatically with Python. Best for:
- Anime/character-themed decks (dark violet aesthetic, star fields, decorative shapes)
- Presentations that need custom graphics (gradients, dotted separators, floating elements)
- Any scenario where you want hand-crafted visual effects without a template

## Installation

```bash
pip install python-pptx Pillow lxml
```

On systems with PEP 668 protection (Python 3.14+): `pip install python-pptx --break-system-packages`

## Sandbox Execution Pattern

`execute_code()` does NOT have `python-pptx` — scripts must be written to disk and run via terminal:

```python
# 1. Write script to temp file
write_file("/tmp/make_ppt.py", "...python code...")

# 2. Execute via terminal
terminal("python3 /tmp/make_ppt.py")
```

PPT output path: absolute paths work, including `/mnt/c/Users/<user>/Desktop/filename.pptx` (Windows desktop via WSL).

## Visual Techniques

### Vertical Gradient Background

python-pptx has no native gradient. Simulate with thin stacked rectangles:

```python
def gradient_bg(slide, color_top, color_bottom, steps=60):
    w, h = prs.slide_width, prs.slide_height
    for i in range(steps):
        t = i / (steps - 1)
        r = int(color_top[0] + (color_bottom[0] - color_top[0]) * t)
        g = int(color_top[1] + (color_bottom[1] - color_top[1]) * t)
        b = int(color_top[2] + (color_bottom[2] - color_top[2]) * t)
        strip_h = Emu(h // steps)
        top = Emu(i * (h // steps))
        s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(0), top, w, strip_h + Emu(1))
        s.fill.solid()
        s.fill.fore_color.rgb = RGBColor(r, g, b)
        s.line.fill.background()
```

### Star Field / Night Sky

Scatter small ovals with random brightness:

```python
def stars(slide, n=30, seed=42):
    random.seed(seed)
    w, h = prs.slide_width, prs.slide_height
    for _ in range(n):
        x = random.randint(80000, int(w) - 80000)
        y = random.randint(80000, int(h) - 80000)
        sz = random.choice([100000, 160000, 220000])
        d = slide.shapes.add_shape(MSO_SHAPE.OVAL, Emu(x), Emu(y), Emu(sz), Emu(sz))
        d.fill.solid()
        a = random.uniform(0.3, 0.8)
        v = int(255 * a)
        d.fill.fore_color.rgb = RGBColor(v, v, int(v * 0.9))
        d.line.fill.background()
```

### Floating Decorative Dots ("Notes")

Ovals with rotation as abstract musical notes:

```python
def float_note(slide, x, y, size_in, color, rotation=0):
    n = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, size_in, size_in)
    n.fill.solid()
    n.fill.fore_color.rgb = color
    n.line.fill.background()
    n.rotation = rotation
```

### Dotted Separator Line

Series of tiny ovals along a horizontal line:

```python
def dot_sep(slide, y, x_from, x_to, color, step=150000, dot_size=60000):
    for x in range(int(x_from), int(x_to), step):
        d = slide.shapes.add_shape(MSO_SHAPE.OVAL, Emu(x), Emu(y), Emu(dot_size), Emu(dot_size))
        d.fill.solid()
        d.fill.fore_color.rgb = color
        d.line.fill.background()
```

### Glow Lines / Light Rays

Connector shapes from a source point:

```python
line = slide.shapes.add_connector(1, Emu(x_start), Emu(y_top), Emu(x_end), Emu(y_end))
line.line.color.rgb = RGBColor(0x7e, 0xd4, 0xe6)
line.line.width = Pt(0.5 + i * 0.3)
line.line.fill.solid()
```

### Rounded Rect Cards

Primary content container:

```python
card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
card.fill.solid()
card.fill.fore_color.rgb = CARD_BG
card.line.color.rgb = BORDER_COLOR
card.line.width = Pt(0.8)
```

## Anime/Character Theme Palette

A proven palette for dark, elegant character decks (tested with Selena/战双帕弥什):

| Role | Hex | RGB |
|------|-----|-----|
| BG top (darkest) | `#120828` | `(18, 8, 40)` |
| BG bottom | `#1e123a` | `(30, 18, 58)` |
| Card BG | `#251842` | `(37, 24, 66)` |
| Card border | `#7c5cbf` | `(124, 92, 191)` |
| Accent pink (titles) | `#ec9ec7` | `(236, 158, 199)` |
| Accent gold (subtitles) | `#f5d47a` | `(245, 212, 122)` |
| Accent teal (quotes) | `#7ed4e6` | `(126, 212, 230)` |
| Primary text | `#ffffff` | `(255, 255, 255)` |
| Body text | `#d8d0ea` | `(216, 208, 234)` |
| Muted text | `#aa9ecc` | `(170, 158, 204)` |

## Common Layout Patterns

### Ticket Stub Card

A card with a dashed-line separator and structured rows:

```
┌─────────────────────────┐
│   🎟 演 出 票 根  #001    │
├─・─・─・─・─・─・─・─・─・─・┤
│ 🎤 主唱    赛琳娜         │
│ 🎸 伴奏     Hermes × DS   │
│ 📍 场地     终端 → QQ     │
└─────────────────────────┘
```

Implement with: rounded rect card + `dot_sep()` across the card width + textboxes for each row.

### Character Profile Card

Left: icon + role tags. Right: attributes in lines.

### Chat Bubble Cards

Two offset rounded rects with different border colors, italic dialog text:

```python
bubble = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
bubble.fill.solid()
bubble.fill.fore_color.rgb = RGBColor(0x3a, 0x25, 0x6a)
bubble.line.color.rgb = ACCENT_COLOR
bubble.line.width = Pt(1)
# set text via bubble.text_frame
tf = bubble.text_frame
tf.word_wrap = True
tf.margin_left = Inches(0.4)
p = tf.paragraphs[0]
p.text = "💬 dialog text here"
p.font.italic = True
p.font.size = Pt(17)
p.font.color.rgb = ACCENT_COLOR
```

### Two-Column Content Split (Minimalist Anime Card Layout)

A proven layout for exact-copy presentations where the user provides all text:

```
┌─────────────────┬──────────────────┐
│   大标题         │  ✨ 项目亮点      │
│   副标题         │                  │
│                 │  🔧 条目1         │
│  📋 项目简介     │  💬 条目2         │
│  (段落文字)      │  🎭 条目3         │
│                 │  🌙 条目4         │
│  🎯 创作初衷     │                  │
│  (段落文字)      │                  │
└─────────────────┴──────────────────┘
```

**Structure:**
- Left column: 1-2 rounded rect cards stacked vertically (title + paragraph text)
- Right column: 1 tall card with icon + bold title + description rows
- Each row has a dot-separator between items for visual spacing

**When to use:** The user gives exact copy with clearly defined sections (简介, 初衷, 亮点 / 人设, 风格, 玩法). Preserve their section headers and exact wording; don't rewrite.

**For right-column detail items (like 趣味玩法):**
```python
plays = [
    "✦ 日常闲聊唠嗑，轻松打发闲暇时光",
    "✦ 倾诉心情心事，收获温柔暖心安慰",
    "✦ 畅谈喜好爱好，沉浸式次元互动",
]
bx_pl = s2.shapes.add_textbox(Inches(7.3), Inches(4.65), Inches(5.2), Inches(1.8))
bx_pl.text_frame.word_wrap = True
for i, txt in enumerate(plays):
    p = bx_pl.text_frame.paragraphs[0] if i == 0 else bx_pl.text_frame.add_paragraph()
    p.text = txt
    p.font.size = Pt(12)
    p.font.color.rgb = LIGHT_TEXT
    p.font.name = '微软雅黑'
    p.space_after = Pt(4)
```

Each bullet gets its own paragraph via `add_paragraph()`, which keeps the text inside one text box for clean alignment.

## Textbox Pattern (Multiline)

```python
def add_multiline_textbox(slide, left, top, width, height, lines, ...):
    bx = slide.shapes.add_textbox(left, top, width, height)
    tf = bx.text_frame
    tf.word_wrap = True
    for i, (text, opts) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = text
        p.font.size = Pt(opts.get('size', 16))
        p.font.color.rgb = opts.get('color', WHITE)
        p.font.bold = opts.get('bold', False)
        p.font.name = '微软雅黑'
        p.space_after = Pt(opts.get('space_after', 6))
        p.alignment = alignment
```

Each line is a tuple `(text, {opts_dict})` where opts can include: `size`, `color`, `bold`, `space_after`, `italic`.

## Pitfalls

- **`execute_code` lacks python-pptx** — always use `write_file()` + `terminal()` pattern
- **Font fallback**: On WSL/Linux, Chinese fonts like 微软雅黑 may not render. The font name is embedded for Windows/Mac rendering; the terminal preview may show fallback fonts but the PPT works when opened on Windows.
- **python-pptx has no native gradient fill** — use stacked rects or stick to solid colors
- **No direct transparency/alpha on shape fills** — simulate with RGB brightness blending
- **Shape rotation** is supported but the pivot is the shape's top-left corner, not center

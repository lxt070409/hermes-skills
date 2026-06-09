# Fresh & Elegant Theme (清新淡雅) — python-pptx

## When to Use

Use this theme for presentations that need a **light, airy, approachable** look — school reports, product demos, non-technical audiences, English presentations, and any context where "dark mode" feels too heavy. Complements the dark/anime theme in `python-pptx-creative.md` when you need the opposite mood.

## Color Palettes

### Cool-Toned (Default)

| Role | Hex | RGB | Usage |
|------|-----|-----|-------|
| BG (off-white) | `#F7F6F3` | (247, 246, 243) | Slide backgrounds |
| BG (cream) | `#FAF8F5` | (250, 248, 245) | Alternate slides |
| Card BG | `#FFFFFF` | (255, 255, 255) | Content cards |
| Card border | `#E8E6E0` | (232, 230, 224) | Card outlines |
| Primary (sage teal) | `#5B9B8C` | (91, 155, 140) | Titles, number circles, section labels |
| Secondary (soft mauve) | `#C4A7C4` | (196, 167, 196) | Alternative accent for balance |
| Accent (warm sand) | `#E8C49C` | (232, 196, 156) | Tertiary accent, diagrams |
| Text dark | `#2D3436` | (45, 52, 54) | Body text |
| Text medium | `#7F8C8D` | (127, 140, 141) | Subtitle, metadata |
| Text light | `#B0BABB` | (176, 186, 187) | Page numbers, footnotes |

### Grapefruit Pink (西柚色 — user-specific preference)

| Role | Hex | RGB | Usage |
|------|-----|-----|-------|
| BG (off-white) | `#F7F6F3` | (247, 246, 243) | Slide backgrounds (unchanged) |
| Card BG | `#FFFFFF` | (255, 255, 255) | Content cards (unchanged) |
| Card border | `#E8E6E0` | (232, 230, 224) | Card outlines (unchanged) |
| Gradient top (deep coral) | `#D9686C` | (217, 104, 108) | Title slide gradient band start |
| Gradient bottom (peach pink) | `#F2C4B8` | (242, 196, 184) | Title slide gradient band end |
| Text dark | `#2D3436` | (45, 52, 54) | Body text |
| Text medium | `#7F8C8D` | (127, 140, 141) | Subtitle, metadata |

**Gradient values for grapefruit-pink title/end bands:**

```python
# Slide 1 (top→bottom, deeper coral → light peach pink)
r = int(0xD9 + (0xF2 - 0xD9) * t)  # 0xD9 → 0xF2
g = int(0x68 + (0xC4 - 0x68) * t)  # 0x68 → 0xC4
b = int(0x6C + (0xB8 - 0x6C) * t)  # 0x6C → 0xB8

# Slide 10 (reversed: bottom→top, same values reversed)
t = 1 - (i / 29)
# same RGB interpolation values
```

**Preference note**: This user specifically requests grapefruit pink (西柚色) for gradient bands
on title and end slides. They perceive cool tones (teal → mauve) as less appealing.
If they request a color change on gradient bands, prefer warm/pink tones over cool ones.

### Warm-Toned (Alternative — user-requested "暖色")

| Role | Hex | RGB | Usage |
|------|-----|-----|-------|
| BG (off-white) | `#F7F6F3` | (247, 246, 243) | Slide backgrounds (unchanged) |
| Card BG | `#FFFFFF` | (255, 255, 255) | Content cards (unchanged) |
| Card border | `#E8E6E0` | (232, 230, 224) | Card outlines (unchanged) |
| Primary (terracotta) | `#C98B6B` | (201, 139, 107) | Titles, section labels |
| Secondary (peach cream) | `#EED7C0` | (238, 215, 192) | Gradient end for title/end slides |
| Accent (golden sand) | `#E8C49C` | (232, 196, 156) | Tertiary accent, diagrams |
| Text dark | `#2D3436` | (45, 52, 54) | Body text |
| Text medium | `#7F8C8D` | (127, 140, 141) | Subtitle, metadata |
| Text light | `#B0BABB` | (176, 186, 187) | Page numbers, footnotes |

**Gradient values for warm-toned title/end bands:**

```python
# Slide 1 (top→bottom warm)
r = int(0xC9 + (0xEE - 0xC9) * t)  # 0xC9 → 0xEE
g = int(0x8B + (0xD7 - 0x8B) * t)  # 0x8B → 0xD7
b = int(0x6B + (0xC0 - 0x6B) * t)  # 0x6B → 0xC0

# Slide 10 (reverse: bottom→top warm)
t = 1 - (i / 29)
# same RGB interpolation values
```

## Font Pairing

```
Headers:  Calibri Light (clean, modern, thin)
Body:     Calibri (highly readable, pairs well)
```

Font sizes: Title 36-44pt, Section header 18-24pt, Body 14-16pt, Captions 11-12pt.

## Key Visual Techniques

### 1. Gradient Title/End Bands (Stacked Rectangles)

python-pptx has no native gradient. Simulate with thin stacked rects at top/bottom of title and end slides:

```python
for i in range(30):
    t = i / 29  # or 1 - (i/29) for reversed gradient
    r = int(0x5B + (0xC4 - 0x5B) * t)  # interpolate between two colors (cool)
    g = int(0x9B + (0xA7 - 0x9B) * t)
    b = int(0x8C + (0xC4 - 0x8C) * t)
    strip_h = Emu(int(H) // 60)
    top = Emu(i * int(H) // 60)
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(0), top, W, strip_h + Emu(1))
    s.fill.solid()
    s.fill.fore_color.rgb = RGBColor(r, g, b)
    s.line.fill.background()
```

For end slides, reverse `t` so the gradient goes darkest→lightest.

**⚠️ PITFALL — Floating Decorative Dots (DO NOT USE on title/end slides)**

Some users perceive random low-alpha dark dots on gradient backgrounds as unsightly
"黑斑点" (black spots). The intended subtle texture effect backfires visually,
especially on warm or light gradients. **Avoid floating decorative dots entirely
on title slides and end/thank-you slides.** The gradient band alone, with clean
white text, is sufficient for a polished look.

The code below is listed here as a historical reference / what‑not‑to‑do:

```python
# ❌ DO NOT USE — users perceive these as "black spots"
import random
random.seed(42)
for _ in range(15):
    x = random.randint(200000, int(W) - 200000)
    y = random.randint(300000, int(H) - 300000)
    sz = random.choice([80000, 120000, 180000])
    d = slide.shapes.add_shape(MSO_SHAPE.OVAL, Emu(x), Emu(y), Emu(sz), Emu(sz))
    d.fill.solid()
    alpha = random.uniform(0.08, 0.25)
    v = int(255 * alpha)
    d.fill.fore_color.rgb = RGBColor(v, v, v)
    d.line.fill.background()
```

### 2. Dotted Separator Lines (SAFE alternative — use everywhere)

A row of tiny ovals used as a subtle divider (instead of solid lines):

```python
def add_dot_separator(slide, left, top, width, color, dot_size=Emu(50000), step=Emu(120000)):
    x_start = int(left)
    x_end = int(left + width)
    for x in range(x_start, x_end, int(step)):
        d = slide.shapes.add_shape(MSO_SHAPE.OVAL, Emu(x), top, dot_size, dot_size)
        d.fill.solid()
        d.fill.fore_color.rgb = color
        d.line.fill.background()
```

These are much smaller, positioned on a clear path, and never perceived as spots.

### 3. Numbered Circle Badges

For outline/agenda items — small filled circles with a number inside:

```python
def add_icon_circle(slide, left, top, size=Emu(500000), color=PRIMARY):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, size, size)
    c.fill.solid()
    c.fill.fore_color.rgb = color
    c.line.fill.background()
    return c
```

Then overlay with a centered textbox at the same position.

### 4. Rounded Card Containers

Primary content unit for organizing text in blocks:

```python
def add_rounded_card(slide, left, top, w, h, bg=CARD_BG, border=BORDER, border_width=Pt(1)):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, w, h)
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = border
    card.line.width = border_width
    card.shadow.inherit = False  # clean, no shadow
    return card
```

### 5. Section Label Pattern

Top-left label with a short dotted line underneath, used consistently on content slides:

```python
def section_label(slide, text):
    add_textbox(slide, Inches(0.6), Inches(0.4), Inches(5), Inches(0.4),
                text, font_size=11, color=PRIMARY, bold=True)
    add_dot_separator(slide, Inches(0.6), Inches(0.78), Inches(1.2),
                      color=PRIMARY, dot_size=Emu(35000), step=Emu(80000))
```

## Common Layout Patterns

### A) Two-Column Split (Content + Architecture)

```
┌────────────────────┬────────────────────┐
│ 01 · TITLE         │                    │
│                     │   How It Works     │
│  Feature descriptions│                    │
│  in card layout     │  [Hermes Agent]    │
│                     │      ↓             │
│                     │  [Skills Layer]    │
│                     │      ↓             │
│                     │  [LLM · TTS · API] │
│                     │                    │
└────────────────────┴────────────────────┘
```

Left: rounded card with bold header + bullet list
Right: rounded card with centered architecture diagram (connected boxes + arrows)

### B) Three-Column Card Comparison

For concepts with 3 equal-weight components (Skills / Soul / Memory):

```
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ 🧩 Skills   │ │ 💫 Soul     │ │ 🧠 Memory   │
│ Procedural  │ │ Persona &   │ │ Persistent  │
│ Knowledge   │ │ Character   │ │ Knowledge   │
│             │ │             │ │             │
│ • item 1    │ │ • item 1    │ │ • item 1    │
│ • item 2    │ │ • item 2    │ │ • item 2    │
│ • ...       │ │ • ...       │ │ • ...       │
└─────────────┘ └─────────────┘ └─────────────┘
```

Each card: rounded rect, title in accent color, subtitle italic, dotted separator, bullet list.

### C) Pipeline/Flow Diagram (Horizontal)

For sequential steps (e.g., evaluation pipeline):

```
[Step 1] → [Step 2] → [Step 3] → [Step 4] → [Step 5]
```

Each step: rounded rect, colored accent, bold text. Arrows between them via `MSO_SHAPE.RIGHT_ARROW`.

### D) Architecture Flow (Vertical)

For processing chains (message flow, data pipeline):

```
[📱 QQ App] 
     ↓
[WebSocket] 
     ↓
[Gateway] 
     ↓
[Agent] 
     ↓
[LLM]
```

Vertical chain: rounded rects with `MSO_SHAPE.DOWN_ARROW` connectors.

## Page Number Pattern

```python
def page_number(slide, num, total=10):
    add_textbox(slide, Inches(12.2), Inches(7.0), Inches(1), Inches(0.4),
                f'{num}/{total}', font_size=11, color=TEXT_LIGHT,
                alignment=PP_ALIGN.RIGHT)
```

Place on every content slide (not title/end slides) at bottom-right corner.

## Complete Slide Structure Examples

### Title Slide (Clean — No Decorative Dots)

```
1. Set off-white BG
2. Gradient band (full-width, 30 stacked rects) from warm terracotta → peach cream
   (or cool sage → mauve for the default palette)
3. Title text (large, white, bold, centered)
4. Subtitle text (smaller, light gray, italic, centered)
5. Dotted separator line under subtitle
6. Metadata line (small, muted, centered)
7. Author/date line (small, muted, centered)
```

### Content Slide (Standard)

```
1. Set off-white BG
2. Section label (top-left: label + short dotted line)
3. Content title (large, dark, bold)
4. One or more rounded cards containing text/content
5. Diagrams or visual elements as needed (architecture boxes, pipeline flows, comparison columns)
6. Page number (bottom-right, muted)
```

## Companion Speech Script

When generating a PPT for a **presentation assignment** (school report, English presentation, etc.),
ALWAYS offer to generate a corresponding speech script `.txt` file alongside the PPT.

The script should:
- Mirror the PPT slide‑by‑slide in a clear sectioned format
- Include an estimated speaking‑time note at the bottom
- Use a clean ASCII‑box header with presentation title
- Be saved to the same output directory as the PPT

Recommended filename pattern: `{PPT_Basename}_Speech.txt`

## Notes on Text Richness

For "text-rich" presentations (用户要求文字丰富):
- Use cards to organize dense content into digestible blocks
- Keep paragraphs short (2-4 lines max per card section)
- Use bold headers and italic summaries to create visual hierarchy
- Add emoji/icon prefixes to bullet items for quick scanning
- Leave generous margins (0.3-0.5" minimum) even with lots of text
- Let bullet lists breathe — space_after=3 to 6pt between items

## Image Uniqueness (CRITICAL)

When building a PPT that uses stock photos, **every image file must appear exactly once**. Users notice and explicitly reject repeated images.

**Before coding:** plan the per-slide image allocation explicitly. Create a comment block mapping each slide to its unique image(s). Count: if you need 19 image placements across 16 slides and you only have 14 images, download more first.

**After coding:** validate by grepping the script for all `.jpg` references and checking no filename appears more than once. When using variable references in loops (e.g., `img(sl, im, ...)`), search for ALL `.jpg` string literals in the file, not just the `img()` call arguments.

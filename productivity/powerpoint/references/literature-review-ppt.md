# Literature Review / Academic PPT Pattern

## When to Use

Use this pattern for **English final presentations, literature review defenses, academic paper presentations** — any context where the core content is a structured review of academic literature with identified research questions, methodology, findings, and conclusions.

## Slide Architecture (16 Slides)

The proven pattern uses exactly these slide types in this order:

### Core Sequence

| # | Slide Type | Purpose |
|---|------------|---------|
| 1 | **Title** | Paper title, subtitle, author affiliation | 
| 2 | **Outline** | Roadmap of presentation sections |
| 3 | **Research Background** | Context + key statistics |
| 4 | **Problem Statement + RQs** | Research gap + 3 numbered research questions |
| 5 | **Literature Synthesis Overview** | 3 perspective cards in one slide (visual compare) |
| 6 | **Perspective 1 Detail** | Negative/dominant view with quote callouts |
| 7 | **Perspective 2 Detail** | Positive/optimistic view with flow diagram |
| 8 | **Perspective 3 Detail** | Balanced/neutral view (two-column pros/cons) |
| 9 | **Methodology** | Funnel diagram + inclusion/exclusion criteria |
| 10 | **Finding 1** | Key evidence with image + warning badge |
| 11 | **Finding 2** | Data visualization (bar chart) + quote overlay |
| 12 | **Finding 3 + Research Gap** | Positive result + gap highlight + bottom banners |
| 13 | **Discussion** | Theory (left) + Practice (right) columns |
| 14 | **Conclusion** | Summary + 3 stakeholder recommendation cards |
| 15 | **References** | Core citations + image collage |
| 16 | **Thank You / Q&A** | Closing quote + decorative images |

### Variants

- **Shorter versions** (10-12 slides): Merge Perspectives 1-2-3 into a single synthesis slide, merge Findings 1-2 into one slide, drop the Discussion standalone (put implications inside Conclusion).
- **Longer versions** (20+ slides): Split each Finding into 2 slides (evidence + implications), add a dedicated Limitations slide, add "Future Research" as a separate slide after Conclusion.
- **Methods-heavy papers** (engineering, CS): Add a separate "Research Design" slide between Methodology and Findings. Add a "Data Collection" details slide.

## Layout Patterns by Slide Type

### Title Slide (Slide 1)

```
┌───────────────────────────┬──────────────┐
│  [white card]             │              │
│                           │  [Image]     │
│  Italic subtitle          │  Students    │
│  BOLD PAPER TITLE         │  studying    │
│  ── 2-line max  ──         │              │
│                           │              │
│  Type + Presentation Name │              │
│  Affiliation · Year       │              │
└───────────────────────────┴──────────────┘
```

**Implementation:**
- Large decorative circles (60% translucent) create a layered background
- White rounded card offset to the left
- Image on the right, same height as the card
- Three small decorative dots (coral/peach gradient) anchor the bottom-right of the card

### Background / Problem Slides (3-4)

```
┌──────────────────────────────────────────────┐
│  ●  Bullet 1 with key stat                    │
│  ●  Bullet 2 with citation                    │
│  ●  Bullet 3 explains consequence            │
│                                               │
│     → Deeper insight                          │
├──────────────────────┬───────────────────────┤
│   [Text, ~65% width] │ [Image + Stat Badge]  │
│                       │  [Extra card with     │
│                       │   stats breakdown]    │
└──────────────────────┴───────────────────────┘
```

**Research Questions (Slide 4):** Numbered cards with circled numbers (`01`, `02`, `03`) in three distinct accent colors (coral, blue, green). Each card has the question text next to it. Stack vertically on the left, images on the right.

### Three-Perspective Overview (Slide 5)

Three equal-width rounded cards side by side:
```
┌─────────────┐  ┌─────────────┐  ┌─────────────┐
│  [Image]    │  │  [Image]    │  │  [Image]    │
│             │  │             │  │             │
│  TITLE      │  │  TITLE      │  │  TITLE      │
│  Subtitle   │  │  Subtitle   │  │  Subtitle   │
│  (italic)   │  │  (italic)   │  │  (italic)   │
│             │  │             │  │  │
│  Description│  │  Description│  │  Description│
│  w/citation │  │  w/citation │  │  w/citation │
└─────────────┘  └─────────────┘  └─────────────┘
     Coral            Green            Blue
```

Each card: image at top, bold title in accent color, italic subtitle, source description. Color each card's title in a different role-based color (negative→coral, positive→green, balanced→blue).

### Balanced View (Slide 8) — Two-Column Comparison

```
┌─────────────────────┐  ┌─────────────────────┐
│  ❌ UNCONTROLLED    │  │  ✅ REGULATED       │
│  AI Use             │  │  AI Use             │
│  [Image: loneliness]│  │  [Image: teamwork]  │
│                     │  │                     │
│  → Consequence 1    │  │  → Action 1        │
│  → Consequence 2    │  │  → Action 2        │
│  → Consequence 3    │  │  → Action 3        │
└─────────────────────┘  └─────────────────────┘
└─────────────── Key quote banner ───────────────┘
```

Full-width bottom banner with the central insight quote in a coral badge.

### Methodology (Slide 9) — Funnel Diagram

```
┌──────────────────────────────────────────────┐
│  ◆  Research Design: Narrative Lit Review     │
│  ◆  Databases: WoS, ACM, Google Scholar       │
│  ◆  Search formula (Boolean)                  │
│  ◆  Period: 2020-2025                         │
│                                                │
├──────────────────────┬───────────────────────┤
│  [Text left]         │  FUNNEL                │
│                      │  ┌────────┐            │
│                      │  │ 32  →  │            │
│                      │  │ 18  →  │            │
│                      │  │  8  →  │            │
│                      │  │  5 core │           │
│                      │  └────────┘            │
│                      │  Inclusion/Exclusion   │
└──────────────────────┴───────────────────────┘
```

The funnel: progressively narrowing colored bars, each labeled with stage name and paper count. Use 4 stages: Initial Search → Title/Abstract → Full-text Review → Final Selection.

### Findings with Data Viz (Slide 11)

```
┌───────────────────────┬──────────────────────┐
│  ◆  Finding statement │  [Card: Bar chart]    │
│                       │                       │
│  ◆  Evidence bullet 1 │    ████  High         │
│                       │    ██    Medium       │
│  ◆  Evidence bullet 2 │    █     Low          │
│                       │                       │
│  ◆  Key quote         │  Image + quote overlay│
└───────────────────────┴──────────────────────┘
```

Y-axis label "Loneliness ↑" on the left, three bars in green→yellow→coral gradient.

### Finding 3 + Research Gap (Slide 12)

```
┌───────────────┐  ┌───────────────┐
│  ✨ POSITIVE  │  │  🔍 GAP      │
│  [Finding]    │  │  [Problem]    │
│               │  │               │
│  • Evidence   │  │  • What's     │
│  • Evidence   │  │    missing    │
│  • Caveat     │  │  • Why it     │
│               │  │    matters    │
└───────────────┘  └───────────────┘
└─────── Key insight banner ───────┘
└─── [3 mini-images at bottom] ───┘
```

Two-column layout: left card has positive finding (green), right card has research gap (coral). Bottom has a coral badge with key insight, then three equal-width thumbnails.

### Conclusion (Slide 14) — Stakeholder Cards

```
┌──────────────────────────────────────────────┐
│  Summary paragraph + main image               │
├───────────────┬───────────────┬───────────────┤
│  🏫 UNI      │  👩‍🏫 TEACHER │  🧑‍🎓 STUDENT  │
│  [Image]      │  [Image]      │  [Image]      │
│  Action 1     │  Action 1    │  Action 1     │
│  Action 2     │  Action 2    │  Action 2     │
└───────────────┴───────────────┴───────────────┘
```

Top: full-width card with summary text + an image. Bottom: three cards, each with an image, bold title in a distinct accent color, and two action items.

### References (Slide 15)

```
┌─────────────────────────────────────┬─────────┐
│  [1] Citation in full               │ [Img 1] │
│  [2] Citation in full               │         │
│  [3] Citation in full               ├─────────┤
│  [4] Citation in full               │ [Img 2] │
│  [5] Citation in full               │         │
│                                     ├─────────┤
│                                     │ [Img 3] │
└─────────────────────────────────────┴─────────┘
```

Citations on the left (reduced font 12-13pt), three vertically stacked images on the right.

## Color Palette (Warm Academic)

| Role | Hex | Usage |
|------|-----|-------|
| BG | `#FFF8F5` | Slide backgrounds |
| Primary accent | `#D9686C` | Titles, badges, negative view, numbered circles |
| Secondary accent | `#F2C4B8` | Decorative circles, card borders |
| Light accent | `#FCE4DC` | Bottom banners, tertiary fills |
| Dark text | `#4A3728` | Body text |
| Sub text | `#6B5A4E` | Subtitles, metadata |
| Green accent | `#7EC8A0` | Positive view, alternative RQ card |
| Blue accent | `#7EBBDD` | Balanced view, alternative RQ card |
| Yellow accent | `#F0D06E` | Medium-level data bars |

## Decoration Patterns

1. **Top/bottom accent lines**: Thin horizontal bars (`0.06` to `0.08` inches) in coral/peach at the very top and bottom of every content slide.
2. **Decorative circles**: Large circles (60-80% opacity) in peach/cream positioned off-canvas (half-visible at corners). Two per slide maximum.
3. **Left accent strip**: A thin vertical bar (0.05" wide, 1" tall) at x=0.5", y=0.5" in coral.
4. **Quote callout cards**: Small rounded rects beneath images with italic text in dark sub color.
5. **Image text overlays**: Small italic labels placed directly over images at bottom edge, white font with shadow implied by position.

## Image Density Requirements

- **Every slide must have at least one image** — no text-only slides.
- Content-dense slides (text-heavy left column) should have 1-2 images on the right.
- Conclusion and title/end slides should have 3 images.
- References should have a 3-image vertical stack on the right side.
- When images are scarce, use full-width decorative shapes or data visualizations (bar charts, funnel diagrams) as visual elements.

## ⚠️ CRITICAL: Image Uniqueness Rule

**NEVER reuse the same image across multiple slides.** Every image file must appear exactly once in the entire presentation. Users will notice and explicitly reject repeated images.

**Workflow to guarantee uniqueness:**

1. **Count your images first.** List all available image files. If you have fewer images than slides + image slots, download more BEFORE coding.
2. **Plan the allocation before writing code.** Create an explicit per-slide image map (a comment block or dict) assigning each image to exactly one slide. Use each filename exactly once.
3. **Validate after generation.** Run grep on the script to count filename occurrences. Every `.jpg` reference should have count=1.
4. **When using variable references** (e.g., `img(sl, im, ...)` where `im` comes from a loop), the filenames will not appear as string literals in `img()` calls. Validate by searching for ALL `.jpg` string literals in the file instead.
5. **If you need more images**, download additional ones from Pexels CDN (see table below) before starting the allocation.

**Pitfall:** Do not rely on visual memory to track which images you've used across 16 slides. Write down the allocation explicitly. When the user says "图片都是重复的," it means every duplicate is noticeable and unacceptable.

## Pexels Image IDs for Academic Topics

| Theme | Working Photo IDs |
|-------|------------------|
| Students with laptops | 5428018 |
| Group discussion | 7092341, 3756679 |
| AI/tech abstract | 8386440, 6153354 |
| AI robot concept | 5483152 |
| Lonely person | 416528 |
| Campus/outdoor | 256490 |
| Collaboration | 3183183 |
| Teamwork | 7176282 |
| Ideas/brainstorming | 8777908 |
| Connection/social | 3747505, 3747486 |
| Library/study | 256455 |
| Student walking / campus life | 3747486 |
| Smartphone / digital life | 6994296 |
| Chat / messaging concept | 7047678 |
| Happy / positive students | 7551598 |
| Coffee shop / study vibe | 8121950 |

Download command:
```
curl -sL -o ~/ppt_images/{name}.jpg "https://images.pexels.com/photos/{ID}/pexels-photo-{ID}.jpeg"
```

**Note on download reliability:** Pexels CDN URLs work WITHOUT any API key -- just the direct URL pattern above. Unsplash requires an API key (DEMO_KEY is rejected). Always prefer Pexels CDN for stock photos.

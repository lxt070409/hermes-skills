# Excalidraw Enrichment Techniques

Session-specific reference for adding decorative/thematic richness to existing `.excalidraw` files. Used when the goal is to enhance visual appeal and thematic fit without changing any existing text.

---

## Session Pattern: 碎片化镜头重构 · 地域饮食叙事

**Task**: Enrich an Excalidraw moodboard about fragmented lens reconstruction of regional Chinese food videos.
**Canvas**: 1200×620, 2 rows × 3 frames + bottom legend.
**Original**: 116 elements → **Final**: 327 elements (198 decorative additions + 13 background/gradient elements).

### What Was Added

**Per frame (approximate counts)**:
- F1 川渝(辣椒红油): ~25 — oil droplets, sizzle lines, chili shapes
- F2 广府(水晶虾饺): ~20 — extra dumplings, pleats, steam, steamer texture
- F3 淮扬(刀工葱花): ~28 — green onion fragments, knife motion lines, cutting board grain
- F4 兰州(清汤牛肉面): ~22 — noodle waves, beef slices, rising steam
- F5 市井(老街灶台): ~20 — flame shapes, sparks, wok silhouette, burner rings
- F6 万家灯火(一桌团圆): ~20 — extra dish circles, chopsticks, warm ambient glow

**Global decorations**: film sprocket holes, corner brackets, camera lens symbols, film reel, flow markers, dashed transition paths, framing borders, background scatter dots.

**Background**: 9-strip warm coral gradient (#D9686C→#F2C4B8) at 25% opacity + vignette edges (12-20% opacity). All background elements locked and indexed with `a-{N}` prefix.

### Key Technical Details

1. **Index sequencing for background**: Use `"a-99"`, `"a-98"`, etc. — the hyphen sorts before the digit "0" in `"a0"`, so these render behind all content elements.

2. **Locking**: Set `"locked": True` on background and purely decorative elements. Never lock interactive elements.

3. **Preserving existing text**: Never modify any element with `"type": "text"`. Only add new elements. The high water mark for existing indices must be tracked via:
   ```python
   all_idx = sorted([e.get("index","a0") for e in elements],
       key=lambda s: [ord(c) if c.isalpha() else (ord('z')+1+int(c)) for c in s])
   ```

4. **Opacity layering**: Background strips at 20-25%. Decorative scatter at 25-60%. Content elements at 80-100%. This preserves legibility of original content.

5. **Canvas dimensions**: 1200×620 was adequate. Film sprockets at y=0 and y=614 fit within bounds. If adding outer frame borders, use thin lines at offset 3-6px from edges.

6. **File format**: minified JSON (single line) — `json.dump(data, f, ensure_ascii=False)`.

### Motif Color Palettes Used

| Frame | Theme | Colors |
|-------|-------|--------|
| F1 | Spicy/Sichuan | `#e03131`, `#ff6b6b`, `#ff8787`, `#f76707`, `#ffa94d` |
| F2 | Steamed/Cantonese | `#f1f3f5`, `#ffffff`, `#dee2e6`, `#adb5bd` |
| F3 | Knife/Huaiyang | `#2b8a3e`, `#69db7c`, `#8ce99a`, `#b2f2bb` |
| F4 | Noodle/Lanzhou | `#fefae0`, `#d4a373`, `#f8d5b3`, `#dee2e6` |
| F5 | Fire/Street | `#e03131`, `#f76707`, `#ff922b`, `#ffa94d`, `#fd7e14` |
| F6 | Family/Warm | `#d0bfff`, `#e5dbff`, `#f3f0ff`, `#fab005` |
| BG | Gradient | `#D9686C` → `#DE7578` → `#E38686` → `#E89996` → `#ECABA8` → `#EFB8B4` → `#F1C1BC` → `#F2C4B8` → `#F2C8BE` |

### Background Image Embedding (PNG)

This session introduced embedding an actual bitmap background image instead of simulating gradients with rectangles:

**Generated with Pillow (10 layers)**: gradient base → vignette → film grain → camera aperture symbols → film sprockets → fragmented geometric shards → light leaks → culinary lines → corner brackets → soft noise. All at 10-35% opacity.

**Pipeline**: `write_file` a `.py` script → run via `source .venv/bin/activate && python script.py` → base64 encode → embed in `data["files"]` → create `type: "image"` element at `index: "a-999"`.

**Pillow availability**: Must use uv venv — the system Python is uv-managed and rejects `pip install`. Workflow: `uv venv`, `uv pip install Pillow`, then run scripts with `.venv/bin/python`.

**Key requirements for Excalidraw image elements**:
- `fileId` must match key in `data["files"]`
- Image must have `type: "image"`, `status: "saved"`, `scale: [1, 1]`
- Set `strokeColor: "transparent"` and `strokeWidth: 0` to avoid unwanted outlines
- `locked: True` to prevent accidental dragging
- After embedding, remove any old gradient-rectangle elements to avoid overlap

See `references/image-backgrounds.md` for full recipe with code.

### Anti-patterns Encountered

- **Don't set `strokeWidth: 0` on rectangles with opacity > 0** — the stroke color defaults to `#1e1e1e` and creates a faint outline. Either set `strokeColor` to match the fill, or accept the minimal edge.
- **Don't use `json.dump(..., indent=2)`** for files that will be hand-opened in Excalidraw — it inflates file size. Minified works fine.
- **Don't scatter elements into areas that contain text** — text elements have invisible bounding boxes. Zone decor to empty spaces.
- **Don't forget `random.seed` portability** — using `random.randint()` is fine for single-session scripts, but results vary between runs. For reproducible outputs, use a fixed seed.

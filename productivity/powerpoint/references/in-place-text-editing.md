# In-Place Text Modification of Existing Complex PPTs

## When to Use This Approach

Use when you need to modify text content of an existing .pptx file that has:
- Custom gradient backgrounds (thin stacked rectangles)
- Decorative shapes (floating dots, star fields, music notes)
- Embedded images at precise positions
- Complex card layouts with rounded rectangles
- Text boxes with specific fonts, sizes, and formatting

Creating from scratch would lose all these design elements. In-place modification preserves them while changing only the text.

## Prerequisites

```bash
pip install python-pptx lxml
```

## Core Technique

### Find Text Box by Content

The most reliable way to identify a text box in a complex slide — shape indices shift between Office versions and after prior edits:

```python
from pptx import Presentation

def find_tb(slide, text_fragment):
    """Find the first shape whose text contains text_fragment."""
    for shape in slide.shapes:
        if shape.has_text_frame and text_fragment in shape.text_frame.text:
            return shape
    return None

def find_tbs(slide, text_fragment):
    """Find all shapes whose text contains text_fragment."""
    results = []
    for shape in slide.shapes:
        if shape.has_text_frame and text_fragment in shape.text_frame.text:
            results.append(shape)
    return results
```

### Replace Text in a Text Box

Clear all but the first paragraph and first run, then set new text. This preserves the original formatting (font, size, color) from the first run:

```python
def set_text(shape, new_text):
    """Replace text in a text box, preserving formatting from first run."""
    if not shape.has_text_frame:
        return
    tf = shape.text_frame
    # Remove all paragraphs except first
    while len(tf.paragraphs) > 1:
        tf.paragraphs[-1]._p.getparent().remove(tf.paragraphs[-1]._p)
    p = tf.paragraphs[0]
    # Remove all runs except first
    while len(p.runs) > 1:
        p.runs[-1]._r.getparent().remove(p.runs[-1]._r)
    if p.runs:
        p.runs[0].text = new_text
    else:
        # No runs exist — create one via lxml
        from pptx.oxml.ns import qn
        nr = p._p.makeelement(qn('a:r'), {})
        nr.append(nr.makeelement(qn('a:rPr'), {}))
        t = nr.makeelement(qn('a:t'), {})
        t.text = new_text
        nr.append(t)
        p._p.append(nr)
```

### Multi-Line Text Boxes

For text boxes with multiple paragraphs (e.g., bullet lists), use the same `set_text` function but include `\n` in the text. Each `\n` becomes a line within the single remaining paragraph/run:

```python
set_text(shape, "Line 1\nLine 2\nLine 3")
```

## Verification

### Full Text Dump

After modifications, extract all text to check for missed old content:

```python
from pptx import Presentation

prs = Presentation("output.pptx")
for idx, slide in enumerate(prs.slides):
    print(f"\n=== SLIDE {idx+1} ===")
    seen = set()
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                t = para.text.strip()
                if t and t not in seen:
                    seen.add(t)
                    print(f"  {t[:120]}")
```

### Checklist of Old Text to Check

Search for these fragments to catch missed replacements:
- Original section titles (e.g., "What is Hermes?", "How It Works")
- Generic AI-assistant text ("personal AI assistant", "the brains and the voice")
- Framework-specific terms being replaced ("Harness is the testing", "Evaluation Pipeline")
- Tool names that appear both in content AND in URLs (use context to distinguish)

### False Positive Awareness

When verifying, be aware that:
- **GitHub URLs** contain repository names that may match tool names in your replacement text → e.g., "Hermes Agent" appears in `github.com/NousResearch/hermes-agent` — this is NOT old text, it's a valid reference URL
- **Diagram labels** that use the tool's actual name (e.g., "Hermes Agent" as a component label in an architecture diagram) are also NOT old text — they're legitimate parts of the new content

## Workflow

### Phase 1: Inspect

Write an inspection script to dump exact text per shape:

```python
from pptx import Presentation
prs = Presentation("input.pptx")
for idx, slide in enumerate(prs.slides):
    print(f"\n=== SLIDE {idx+1} ===")
    for si, shape in enumerate(slide.shapes):
        if shape.has_text_frame:
            for pi, para in enumerate(shape.text_frame.paragraphs):
                t = para.text.strip()
                if t:
                    print(f"  shape[{si}] para[{pi}]: '{t}'")
                    for ri, run in enumerate(para.runs):
                        print(f"    run[{ri}]: '{run.text[:60]}'")
```

### Phase 2: Map Old → New

Build a mapping of text fragments to new content. Use the inspection output to find exact strings:

```python
replacements = {
    "What is Hermes?": "How I Built My Agent",
    "Hermes is an open-source": "I started by cloning the repo...",
    "How It Works": "My Setup Stack",
}
```

## Sequential Replacement — Order Matters

When doing multiple `find_tb` + `set_text` replacements on the SAME slide, replacement ORDER determines correctness:

**WRONG (causes substring collision):**
```python
# First: left card text now contains "WebSocket" after replacement
set_text(tb_left, "System uses WebSocket and Gateway...")
# Second: find_tb("WebSocket") now finds the LEFT CARD, not the flow label!
tb_flow = find_tb(slide, "WebSocket")  # BUG: wrong text box!
set_text(tb_flow, "🔌 NapCat WebSocket")
```

**CORRECT — replace most-specific fragments FIRST:**
```python
# Direct match first (shorter, more likely to collide)
tb = find_tb(slide, "WebSocket")
if tb and tb.text_frame.text.strip() == "WebSocket":  # exact match guard
    set_text(tb, "🔌 NapCat WebSocket")

# Then the longer text that happens to NOW contain "WebSocket"
tb = find_tb(slide, "System Architecture:")
set_text(tb, new_architecture_text)
```

**CORRECT — or use position-based matching for the second pass:**
```python
# First pass: text-based
set_text(slide.shapes[17], "System uses WebSocket and Gateway...")
# Second pass: position-based (safer on same slide)
set_text(slide.shapes[22], "🔌 NapCat WebSocket")  # index from inspection
```

**GOLDEN RULE:** After the FIRST `set_text` on a slide, any subsequent `find_tb` on that slide with a short/ generic fragment is unreliable. Use exact-match guards or position indices for all subsequent replacements on the same slide.

## Shape Loss During Text Modification

In rare cases, modifying text in complex slides causes shapes to disappear from the shape collection. Symptoms: the shape count drops (e.g., from 32 to 21) and flow-diagram boxes, arrows, or label shapes vanish.

**Root cause not fully determined,** but correlates with extensive paragraph/run removal inside `set_text()` on text-heavy slides. Conservative fix:

1. **Minimize `set_text` calls**: batch changes where possible; avoid unnecessary paragraph/run pruning
2. **Verify shape count** after each batch of replacements
3. **If shapes are lost**, rebuild them programmatically with python-pptx:
   ```python
   from pptx.util import Pt, Emu
   from pptx.dml.color import RGBColor
   from pptx.enum.shapes import MSO_SHAPE

   box = slide.shapes.add_shape(
       MSO_SHAPE.ROUNDED_RECTANGLE, x, y, width, height
   )
   box.fill.solid()
   box.fill.fore_color.rgb = CARD_BG
   box.line.color.rgb = BORDER_COLOR
   box.line.width = Pt(1.2)
   # Set text
   tf = box.text_frame
   p = tf.paragraphs[0]
   p.text = "📱  QQ App"
   p.font.size = Pt(13)
   ```

### Phase 3: Apply

Iterate through the mapping, using `find_tb` + `set_text`:

```python
for old_frag, new_text in replacements.items():
    tb = find_tb(slide, old_frag)
    if tb:
        set_text(tb, new_text)
    else:
        print(f"[WARN] Not found: '{old_frag}'")
```

### Phase 4: Verify & Clean

1. Run full text dump
2. Check for any old text fragments still present
3. Run a targeted cleanup pass
4. Re-verify
5. Repeat until clean

```python
# Cleanup pass
for frag in ["Old Text A", "Old Text B"]:
    tb = find_tb(slide, frag)
    if tb:
        set_text(tb, "")  # Clear to empty
```

**Always plan for at least 2-3 cleanup passes.** Complex slides often have text in subtitles, sub-bullets, or small labels that are easy to miss on the first pass.

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| Shape indices change after edits | Never hardcode shape indices; always use text-fragment matching |
| Old text fragments no longer exist after first pass | Dump full text fresh before each cleanup pass |
| Tool names in URLs trigger false positives | Manually inspect each match; don't blanket-replace |
| Empty text boxes leave invisible shapes | Harmless; ignore in verification or use `remove()` to delete shape |
| `set_text()` loses newlines | Use `\\n` within the single string; it renders as line breaks |
| Different text boxes have similar content | Use longer, more unique text fragments for matching |
| **Substring collision (CRITICAL)** | After `set_text(tb, "new text")`, that box now contains "new text keywords" — a later `find_tb(slide, "keyword")` may match IT instead of the intended target. Fix: replace from longest/most-unique fragments first, use **position-based matching** (`slide.shapes[N]`) for subsequent passes on the SAME slide, or check `shape.text_frame.text.strip() == exact_match` instead of `in` |

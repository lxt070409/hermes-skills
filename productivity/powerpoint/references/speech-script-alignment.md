# PPT — Speech Script Alignment

## When to Use

Apply this workflow when the user has BOTH a `.pptx` file and a spoken presentation script (`.docx` or `.txt`), and they need the two to stay structurally consistent. This is common in academic presentation assignments where the content, structure, and delivery must match.

## Prerequisites

```bash
pip install python-docx markitdown[pptx]
```

## Workflow

### Phase 1: Read Both Documents

```python
# Read PPT content
from pptx import Presentation
prs = Presentation("presentation.pptx")
for idx, slide in enumerate(prs.slides):
    print(f"=== Slide {idx+1} ===")
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                t = para.text.strip()
                if t and len(t) > 3:
                    print(f"  {t[:120]}")
```

```python
# Read DOCX speech script
from docx import Document
doc = Document("speech.docx")
for para in doc.paragraphs:
    if para.text.strip():
        print(para.text)
```

### Phase 2: Map Structure

Create a mapping between PPT slides and speech sections. A presentation speech typically follows this cadence:
- **Slide 1 (Title)**: 1 paragraph greeting + introduce topic name
- **Slide 2 (Outline)**: 1-2 paragraphs previewing all sections
- **Slides 3-N (Content)**: 2-4 paragraphs per slide — explain what's shown, then the key takeaway
- **Slide N (Closing)**: 1 paragraph thanking + inviting questions

### Phase 3: Decide Which to Modify

Two scenarios:

**A) Speech is fixed (the user already memorized it)** → Modify the PPT to match the speech structure and section titles.

**B) PPT is fixed (visually polished, graded for design)** → Rewrite the speech to follow the PPT's slide-by-slide narrative. This is more common — the PPT has academic requirements (motives, references, method, etc.) while the speech should naturally talk through each slide.

### Phase 4: Rewrite the Speech (scenario B)

Use python-docx to create a clean speech script:

```python
from docx import Document
from docx.shared import Pt, RGBColor

doc = Document()
style = doc.styles['Normal']
style.font.size = Pt(12)
style.paragraph_format.line_spacing = 1.35

def add_section(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0x33, 0x33, 0x99)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)

def add_para(text):
    p = doc.add_paragraph()
    p.add_run(text).font.size = Pt(12)
    p.paragraph_format.space_after = Pt(4)

# Per-slide speech sections
add_section("Slide N — Section Title")
add_para("Your spoken content here, keyed to what's visible on the slide.")

doc.save("Presentation.docx")
```

### Phase 5: Verify Consistency

Check that:
- Every slide has a corresponding speech section
- Section orders match
- Key terms and examples are consistent between slides and speech
- The speech doesn't mention content not shown on any slide

## Speech Content Pattern Per Slide Type

| Slide Type | Speech Pattern | Length |
|-----------|----------------|--------|
| **Title** | Greeting + introduce topic | 1-2 paragraphs |
| **Outline** | "Let me walk you through what we'll cover..." | 1 paragraph |
| **Concept/Definition** | Explain the concept + why it matters | 2-3 paragraphs |
| **Architecture/Design** | "On the left you can see... On the right is..." | 2-3 paragraphs |
| **Method/Procedure** | Step-by-step, phase-by-phase | 3-5 paragraphs |
| **Innovation** | "What makes this different is..." + examples | 2-3 paragraphs |
| **Demonstration** | "Let me show you..." — narrate each demo | 1 paragraph per demo |
| **Reflection** | Lessons learned + future outlook | 3-5 paragraphs |
| **Closing** | Thank you + Q&A invitation | 1-2 paragraphs |

## Timed Speech Script Format (for assigned presentation durations)

When the user specifies a **target presentation duration** (e.g., "15 minutes"), generate a timed script with explicit per-slide timestamps. This format is essential for rehearsing pace and ensuring the presentation fits within the time limit.

**Format specification:**

```
## [Slide N] Slide Title — MM:SS–MM:SS

[spoken content for this slide]
```

The timestamp indicates when the speaker should START and END each slide. The sum of all per-slide durations should equal the target time.

**Timing guidelines for a 16-slide literature-review PPT:**

| Slide | Duration | Notes |
|-------|----------|-------|
| Title (1) | 30-40s | Brief intro, grab attention |
| Outline (2) | 20-30s | Quick roadmap, don't linger |
| Background (3) | 1:00-1:30 | Key stats, establish importance |
| Problem & RQ (4) | 1:00-1:20 | Research gap + questions |
| Literature Overview (5) | 0:45-1:00 | Three perspectives at a glance |
| Perspective details (6-8) | 1:00-1:30 each | Deep dive with citations |
| Methodology (9) | 0:45-1:00 | Search + screening + analysis |
| Findings (10-12) | 0:45-1:00 each | Evidence and quotes |
| Discussion (13) | 0:45-1:00 | Theory + practice implications |
| Conclusion (14) | 0:30-0:45 | Summary + recommendations |
| References (15) | 0:15-0:20 | Quick mention, move on |
| Thank You (16) | 0:15-0:30 | Closing statement + Q&A |

**Delivery tips to include in the script:**
- Mark transition phrases (",Now let me walk you through each perspective.") to help the speaker move naturally between slides
- Include pronunciation cues for difficult terms (e.g., "Klimova (KLEE-mo-va)")
- Keep spoken English natural: use contractions, short sentences, rhetorical questions
- Tag optional content that can be cut if running over time with a `[Optional]` prefix

**Output format:** Save as `.md` (for easy reading) to the same directory as the PPT. Name it `{PPT_Basename}_Speech.md`.

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| Speech mentions slide content that no longer exists | Re-read PPT text dump before writing speech |
| PPT has academic requirements not mirrored in speech | Add a slide-by-slide mapping: each academic element maps to one speech section |
| Speech is too long for the presentation time | Keep to 2-4 paragraphs per content slide; 1 for title/closing |
| Chinese user + English presentation | Write speech in natural spoken English, not translation-ese. Use contractions ("it's" not "it is"), short sentences, rhetorical questions |

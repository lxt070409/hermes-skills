---
name: ocr-and-documents
description: "Extract text from PDFs/scans (pymupdf, marker-pdf)."
version: 2.4.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [PDF, Documents, Research, Arxiv, Text-Extraction, OCR]
    related_skills: [powerpoint, document-speed-reader]
---

# PDF & Document Extraction

For DOCX: use `python-docx` (parses actual document structure, far better than OCR).
For PPTX: see the `powerpoint` skill (uses `python-pptx` with full slide/notes support).
This skill covers **PDFs and scanned documents**.

## Step 1: Remote URL Available?

If the document has a URL, **always try `web_extract` first**:

```
web_extract(urls=["https://arxiv.org/pdf/2402.03300"])
web_extract(urls=["https://example.com/report.pdf"])
```

This handles PDF-to-markdown conversion via Firecrawl with no local dependencies.

Only use local extraction when: the file is local, web_extract fails, or you need batch processing.

## Step 2: Choose Local Extractor

| Feature | pymupdf (~25MB) | marker-pdf (~3-5GB) |
|---------|-----------------|---------------------|
| **Text-based PDF** | ✅ | ✅ |
| **Scanned PDF (OCR)** | ❌ | ✅ (90+ languages) |
| **Tables** | ✅ (basic) | ✅ (high accuracy) |
| **Equations / LaTeX** | ❌ | ✅ |
| **Code blocks** | ❌ | ✅ |
| **Forms** | ❌ | ✅ |
| **Headers/footers removal** | ❌ | ✅ |
| **Reading order detection** | ❌ | ✅ |
| **Images extraction** | ✅ (embedded) | ✅ (with context) |
| **Images → text (OCR)** | ❌ | ✅ |
| **EPUB** | ✅ | ✅ |
| **Markdown output** | ✅ (via pymupdf4llm) | ✅ (native, higher quality) |
| **Install size** | ~25MB | ~3-5GB (PyTorch + models) |
| **Speed** | Instant | ~1-14s/page (CPU), ~0.2s/page (GPU) |

**Decision**: Use pymupdf unless you need OCR, equations, forms, or complex layout analysis.

If the user needs marker capabilities but the system lacks ~5GB free disk:
> "This document needs OCR/advanced extraction (marker-pdf), which requires ~5GB for PyTorch and models. Your system has [X]GB free. Options: free up space, provide a URL so I can use web_extract, or I can try pymupdf which works for text-based PDFs but not scanned documents or equations."

---

## pymupdf (lightweight)

```bash
pip install pymupdf pymupdf4llm
```

**⚠️ Fallback when `pip` is unavailable**: Python 3.14+ ships without `ensurepip`. If `pip` is not found, use `uv run --with` to run pymupdf from an ephemeral cache with no permanent install:

```bash
# Try finding uv first
which uv 2>/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh

# Run pymupdf inline without installing anything permanently
uv run --with pymupdf --with pymupdf4llm python3 -c "
import fitz  # pymupdf's import name
doc = fitz.open('document.pdf')
for page in doc:
    print(page.get_text())
"
```

The `uv run --with` pattern downloads pymupdf + dependencies into a temporary ephemeral cache. No venv or permanent install needed. Works on barebones systems, CI containers, and Python 3.14+ where pip is absent.

**Via helper script**:
```bash
python scripts/extract_pymupdf.py document.pdf              # Plain text
python scripts/extract_pymupdf.py document.pdf --markdown    # Markdown
python scripts/extract_pymupdf.py document.pdf --tables      # Tables
python scripts/extract_pymupdf.py document.pdf --images out/ # Extract images
python scripts/extract_pymupdf.py document.pdf --metadata    # Title, author, pages
python scripts/extract_pymupdf.py document.pdf --pages 0-4   # Specific pages
```

**Inline (when pip is available)**:
```bash
python3 -c "
import pymupdf
doc = pymupdf.open('document.pdf')
for page in doc:
    print(page.get_text())
"
```

---

## marker-pdf (high-quality OCR)

```bash
# Check disk space first
python scripts/extract_marker.py --check

pip install marker-pdf
```

**Via helper script**:
```bash
python scripts/extract_marker.py document.pdf                # Markdown
python scripts/extract_marker.py document.pdf --json         # JSON with metadata
python scripts/extract_marker.py document.pdf --output_dir out/  # Save images
python scripts/extract_marker.py scanned.pdf                 # Scanned PDF (OCR)
python scripts/extract_marker.py document.pdf --use_llm      # LLM-boosted accuracy
```

**CLI** (installed with marker-pdf):
```bash
marker_single document.pdf --output_dir ./output
marker /path/to/folder --workers 4    # Batch
```

---

## Arxiv Papers

```
# Abstract only (fast)
web_extract(urls=["https://arxiv.org/abs/2402.03300"])

# Full paper
web_extract(urls=["https://arxiv.org/pdf/2402.03300"])

# Search
web_search(query="arxiv GRPO reinforcement learning 2026")
```

## Split, Merge & Search

pymupdf handles these natively — use `execute_code` or inline Python:

```python
# Split: extract pages 1-5 to a new PDF
import pymupdf
doc = pymupdf.open("report.pdf")
new = pymupdf.open()
for i in range(5):
    new.insert_pdf(doc, from_page=i, to_page=i)
new.save("pages_1-5.pdf")
```

```python
# Merge multiple PDFs
import pymupdf
result = pymupdf.open()
for path in ["a.pdf", "b.pdf", "c.pdf"]:
    result.insert_pdf(pymupdf.open(path))
result.save("merged.pdf")
```

```python
# Search for text across all pages
import pymupdf
doc = pymupdf.open("report.pdf")
for i, page in enumerate(doc):
    results = page.search_for("revenue")
    if results:
        print(f"Page {i+1}: {len(results)} match(es)")
        print(page.get_text("text"))
```

No extra dependencies needed — pymupdf covers split, merge, search, and text extraction in one package.

---

## Tesseract OCR (no-sudo fallback)

When marker-pdf is too heavy (~5GB PyTorch) and pymupdf can't handle a scanned document, Tesseract OCR is the middle ground. It can be installed **entirely without sudo** by extracting .deb packages:

### No-sudo install on Debian/Ubuntu

> 💡 Use `apt-get download -qq` instead of `apt download` to suppress the "WARNING: apt does not have a stable CLI interface" message.

```bash
# 1. Download deb packages (no sudo needed)
mkdir -p /tmp/tess_install && cd /tmp/tess_install
apt-get download -qq tesseract-ocr libtesseract5 libleptonica6
apt-get download -qq tesseract-ocr-chi-sim    # Chinese simplified
apt-get download -qq libjpeg-turbo8 libpng16-16t64 libtiff6
apt-get download -qq libwebp7 libwebpmux3 libgif7 libopenjp2-7
apt-get download -qq liblerc4 libjbig0 libdeflate0 libgomp1
apt-get download -qq libarchive13t64 zlib1g

# 2. Extract binaries and libraries
mkdir -p ~/.local/bin ~/.local/lib ~/.local/share/tessdata
for deb in /tmp/tess_install/*.deb; do
    dpkg-deb -x "$deb" /tmp/tess_extract/
done
cp /tmp/tess_extract/usr/bin/tesseract ~/.local/bin/
cp /tmp/tess_extract/usr/lib/x86_64-linux-gnu/*.so* ~/.local/lib/
cp /tmp/tess_extract/usr/share/tesseract-ocr/*/tessdata/*.traineddata ~/.local/share/tessdata/ 2>/dev/null

# 3. Set environment
export LD_LIBRARY_PATH="$HOME/.local/lib"
export TESSDATA_PREFIX="$HOME/.local/share/tessdata"
export PATH="$HOME/.local/bin:$PATH"

# 4. Verify
tesseract --version
tesseract --list-langs    # Should show chi_sim (Chinese) + others
```

**Language data**: The `tesseract-ocr-chi-sim` package contains Chinese (simplified) data. For English and other languages, the fastest method is the Debian package:

```bash
apt-get download -qq tesseract-ocr-eng
dpkg-deb -x tesseract-ocr-eng*.deb /tmp/tess_extract/
cp /tmp/tess_extract/usr/share/tesseract-ocr/*/tessdata/*.traineddata ~/.local/share/tessdata/
```

Alternatively, from the [tessdata repo](https://github.com/tesseract-ocr/tessdata) (can be slow over raw GitHub):
```bash
curl -sL -o ~/.local/share/tessdata/eng.traineddata \
  "https://github.com/tesseract-ocr/tessdata/raw/main/eng.traineddata"
```

**Why the Debian package method is preferred**: `apt-get download` is faster than `curl` from GitHub raw (proven ~2s vs >60s timeout in this session). Use it whenever the package exists in the distro repos.

### Using pytesseract with local tesseract

```python
# Must set env before importing pytesseract
import os
os.environ['LD_LIBRARY_PATH'] = f"{os.path.expanduser('~')}/.local/lib"
os.environ['TESSDATA_PREFIX'] = f"{os.path.expanduser('~')}/.local/share/tessdata"
os.environ['PATH'] = f"{os.path.expanduser('~')}/.local/bin:" + os.environ.get('PATH', '')

# Need to point pytesseract at the binary
import pytesseract
pytesseract.pytesseract.tesseract_cmd = os.path.expanduser('~/.local/bin/tesseract')

# Now use normally
from PIL import Image
text = pytesseract.image_to_string(Image.open('scan.jpg'), lang='chi_sim+eng')
```

---

## Image / Screenshot OCR (Vision Model Fallback)

When the active model rejects `image_url` inputs (e.g. deepseek-v4-flash only accepts text messages), use tesseract OCR as a text-extraction fallback for images. This works for: screenshots with UI text, scanned document previews, error dialogs, terminal output captures, and any image where the text content matters.

### Investigation Protocol

Before attempting OCR, gather image properties:

```bash
file image.png                            # Format, dimensions, bit depth
python3 -c "from PIL import Image; i=Image.open('image.png'); print(i.size, i.mode)"
```

If the original format fails (RGBA PNG rejected by some pipelines), convert to JPEG:

```python
from PIL import Image
img = Image.open("input.png")
img.convert("RGB").save("output.jpg", "JPEG", quality=95)
```

### Tesseract PSM Modes for Screenshots

Page Segmentation Modes (PSM) significantly affect OCR quality. Different image types need different modes:

| PSM | Value | Best For | Example |
|-----|-------|----------|---------|
| `--psm 3` | Default, auto | General text blocks, paragraphs | Document scans, articles |
| `--psm 6` | Uniform block | Dense text with assumed single layout | Console output, code screenshots |
| `--psm 4` | Single column | Clean single-column UI | Dialog boxes, notifications |
| `--psm 7` | Single line | One-line text | Headers, titles, status bars |
| `--psm 11` | Sparse text | Mixed text/noise | Overlays, watermarked images |

**Always try multiple PSM modes and compare results** — different modes extract different content from the same screenshot. PSM 3 tends to miss small text that PSM 6 catches, while PSM 6 can hallucinate structure that PSM 3 doesn't.

```bash
tesseract screenshot.png stdout -l chi_sim+eng --psm 3 > /tmp/psm3.txt
tesseract screenshot.png stdout -l chi_sim+eng --psm 6 > /tmp/psm6.txt
diff /tmp/psm3.txt /tmp/psm6.txt   # See what each mode caught differently
```

### Combined Execution

```bash
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
export TESSDATA_PREFIX="$HOME/.local/share/tessdata"
export PATH="$HOME/.local/bin:$PATH"

# Compare multiple PSM modes
for psm in 3 4 6 7 11; do
    echo "=== PSM $psm ==="
    tesseract "$IMAGE" stdout -l chi_sim+eng --psm "$psm" 2>/dev/null
done
```

### Chaining with executable analysis

When debugging a third-party binary (installer, emulator, crack), combine OCR (extracting on-screen error text) with `strings` analysis (discovering expected config file names):

```bash
# 1. OCR the error dialog
tesseract error_screenshot.png stdout -l chi_sim+eng --psm 6

# 2. Reverse-engineer config requirements from the binary
strings binary.dll | grep "\.txt" | sort -u
strings binary.exe | grep -i "offline\|online\|config\|setup" | sort -u
```

This pairing is especially useful for game crack / emulator debugging where the error dialog doesn't tell the full story, but the binary strings reveal what config files it's looking for.

---

## Document Speed-Reading Methodology

When the user asks you to "read this document" or the document is large (10+ pages), follow this workflow to deliver results faster and with less effort:

### Phase 1: Pre-read (gather context)

Ask or infer before parsing:
- **"Which part?"** — Are they asking for the whole document or a specific section?
- **"What depth?"** — Summary, deep dive, table extraction, or specific questions?
- **"Skip what?"** — Foreword, acknowledgments, references, code?

**Prompt the user if ambiguous** — a 90-page PDF read cover-to-cover is wasteful when they only need chapter 3.

### Phase 2: Locate the file

Documents may be on the Windows filesystem (WSL). Search strategy:
1. Check common paths: `~/Downloads/`, `~/Desktop/`, `/mnt/c/Users/<user>/Desktop/`, `/mnt/c/Users/<user>/Downloads/`
2. Use `find` with the filename pattern across `/mnt/c/Users/`
3. QQ attachments that weren't saved require the user to resend them to a path you can access

### Phase 3: Choose extraction method

| Document type | Method | Command |
|---|---|---|
| Text-based PDF | pymupdf (fast) | `python3 -c "import fitz; doc=fitz.open('f.pdf'); [print(p.get_text()) for p in doc]"` |
| Scanned/Image PDF | tesseract OCR | Via pytesseract on each page image |
| DOCX | python-docx | `python3 -c "import docx; d=docx.Document('f.docx'); [print(p.text) for p in d.paragraphs]"` |

### Phase 4: Structured output

Tailor output format to the user's stated or implied needs:
- **Overview**: Title, author, page count, chapter list, 1-paragraph summary
- **Deep dive**: Full content with your analysis woven in (as Selena does with musical metaphors)
- **Comparison**: Table format (BERT vs GPT, pymupdf vs marker-pdf, etc.)
- **Q&A**: Answer specific questions by citing relevant sections

When the user says "深入讲解" (deep explanation), provide the full content with interpretive analysis — connect concepts, draw parallels, highlight what matters.

---

## WSL / Windows Filesystem Access

On WSL (Windows Subsystem for Linux), the Windows host filesystem is at `/mnt/c/`. Common document locations:

| Windows path | WSL path |
|---|---|
| `C:\Users\<name>\Desktop\` | `/mnt/c/Users/<name>/Desktop/` |
| `C:\Users\<name>\Downloads\` | `/mnt/c/Users/<name>/Downloads/` |
| `C:\Users\<name>\Documents\` | `/mnt/c/Users/<name>/Documents/` |

Search for user-uploaded documents with:
```bash
find /mnt/c/Users/ -name "*NLP基础*" 2>/dev/null
```
Use Chinese characters in the search pattern when the filename is Chinese.

---

## Notes

- `--break-system-packages` flag is needed for `pip install` on Debian/Ubuntu Python 3.14+ (PEP 668). Use: `python3 -m pip install --break-system-packages pymupdf`
- `web_extract` is always first choice for URLs
- pymupdf is the safe default — instant, no models, works everywhere
- marker-pdf is for OCR, scanned docs, equations, complex layouts — install only when needed
- The tesseract no-sudo install takes ~2 minutes and requires no root
- Both helper scripts accept `--help` for full usage
- marker-pdf downloads ~2.5GB of models to `~/.cache/huggingface/` on first use
- For Word docs: `pip install python-docx` (better than OCR — parses actual structure)
- For PowerPoint: see the `powerpoint` skill (uses python-pptx)
- **All pymupdf imports use `import fitz`** (the real import name), not `import pymupdf`

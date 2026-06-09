#!/usr/bin/env python3
"""
Extract text from scanned/image-based PDFs using Tesseract OCR.
Falls back to pymupdf direct extraction for text-based PDFs.

Usage:
    python scripts/extract_tesseract.py scanned.pdf
    python scripts/extract_tesseract.py scanned.pdf --lang chi_sim+eng
    python scripts/extract_tesseract.py scanned.pdf --lang eng --pages 0-4
    python scripts/extract_tesseract.py scanned.pdf --output output.txt

Dependencies: pymupdf, pytesseract, Pillow (pip install --break-system-packages)
Also requires: tesseract binary + language data (see references/tesseract-no-sudo.md)
"""

import os
import sys
import argparse

# --- Environment setup for local tesseract ---
LOCAL_BIN = os.path.expanduser("~/.local/bin")
LOCAL_LIB = os.path.expanduser("~/.local/lib")
LOCAL_TESS = os.path.expanduser("~/.local/share/tessdata")

if os.path.exists(LOCAL_BIN):
    os.environ.setdefault("LD_LIBRARY_PATH", LOCAL_LIB)
    os.environ.setdefault("TESSDATA_PREFIX", LOCAL_TESS)
    os.environ["PATH"] = f"{LOCAL_BIN}:{os.environ.get('PATH', '')}"

# --- Imports ---
try:
    import fitz  # pymupdf
except ImportError:
    print("ERROR: pymupdf not installed. Run: pip install --break-system-packages pymupdf")
    sys.exit(1)

try:
    import pytesseract
    from PIL import Image
    import io
except ImportError:
    print("ERROR: pytesseract/Pillow not installed. Run: pip install --break-system-packages pytesseract Pillow")
    sys.exit(1)

# Point pytesseract at local binary
if os.path.exists(f"{LOCAL_BIN}/tesseract"):
    pytesseract.pytesseract.tesseract_cmd = f"{LOCAL_BIN}/tesseract"


def page_to_image(page, dpi=300):
    """Convert a PDF page to a PIL Image at given DPI."""
    mat = fitz.Matrix(dpi / 72, dpi / 72)
    pix = page.get_pixmap(matrix=mat)
    img_bytes = pix.tobytes("png")
    return Image.open(io.BytesIO(img_bytes))


def extract_tesseract(doc, lang="eng", page_range=None):
    """Extract text from PDF pages using Tesseract OCR."""
    pages = range(doc.page_count)
    if page_range:
        start, end = page_range
        pages = range(start, min(end + 1, doc.page_count))

    texts = []
    for i in pages:
        page = doc[i]
        img = page_to_image(page)
        text = pytesseract.image_to_string(img, lang=lang)
        texts.append(f"--- Page {i+1} ---\n{text}")

    return "\n".join(texts)


def extract_direct(doc, page_range=None):
    """Try direct text extraction first (faster, no OCR)."""
    pages = range(doc.page_count)
    if page_range:
        start, end = page_range
        pages = range(start, min(end + 1, doc.page_count))

    texts = []
    for i in pages:
        page = doc[i]
        text = page.get_text()
        texts.append(f"--- Page {i+1} ---\n{text}")

    return "\n".join(texts)


def main():
    parser = argparse.ArgumentParser(
        description="Extract text from PDF using Tesseract OCR",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument("input", help="Input PDF file")
    parser.add_argument("--lang", default="eng", help="Tesseract language(s), e.g. chi_sim+eng")
    parser.add_argument("--pages", help="Page range, e.g. 0-4")
    parser.add_argument("--output", "-o", help="Output file (default: stdout)")
    parser.add_argument("--force-ocr", action="store_true", help="Force OCR even for text PDFs")
    parser.add_argument("--dpi", type=int, default=300, help="DPI for OCR (default: 300)")

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"ERROR: File not found: {args.input}")
        sys.exit(1)

    page_range = None
    if args.pages:
        parts = args.pages.split("-")
        page_range = (int(parts[0]), int(parts[1]) if len(parts) > 1 else int(parts[0]))

    doc = fitz.open(args.input)

    # Try direct extraction first unless --force-ocr
    if not args.force_ocr:
        text = extract_direct(doc, page_range)
        # Check if we got meaningful text
        stripped = text.strip()
        if len(stripped) > 50 and any(c.isalpha() for c in stripped):
            # It's a text-based PDF
            pass
        else:
            # Empty or mostly binary — fall back to OCR
            text = extract_tesseract(doc, args.lang, page_range)
    else:
        text = extract_tesseract(doc, args.lang, page_range)

    doc.close()

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"Written to {args.output}")
    else:
        print(text)


if __name__ == "__main__":
    main()

# Tesseract OCR: No-Sudo Installation on Debian/Ubuntu

This reference covers the complete no-sudo installation of Tesseract OCR 5.x
on a Debian/Ubuntu WSL environment, as demonstrated on Ubuntu 25.04 "Resolute"
with Python 3.14.

## Why Tesseract?

- **~50MB total** vs ~5GB for marker-pdf (PyTorch-based)
- Works for scanned/OCR-needed documents
- 100+ language support
- No GPU required

## Complete Install Script

Copy this entire block and run it:

```bash
#!/bin/bash
set -e

# Config
BINDIR="$HOME/.local/bin"
LIBDIR="$HOME/.local/lib"
TESSDIR="$HOME/.local/share/tessdata"
TMPDIR="/tmp/tess_install"

mkdir -p "$BINDIR" "$LIBDIR" "$TESSDIR" "$TMPDIR"
cd "$TMPDIR"

# Step 1: Download all deb packages
echo "=== Downloading packages ==="
apt download tesseract-ocr \
            libtesseract5 \
            libleptonica6 \
            tesseract-ocr-chi-sim \
            libjpeg-turbo8 \
            libpng16-16t64 \
            libtiff6 \
            libwebp7 \
            libwebpmux3 \
            libgif7 \
            libopenjp2-7 \
            liblerc4 \
            libjbig0 \
            libdeflate0 \
            libgomp1 \
            libarchive13t64 \
            zlib1g \
            2>/dev/null

# Step 2: Extract everything
echo "=== Extracting ==="
rm -rf /tmp/tess_extract
mkdir -p /tmp/tess_extract
for deb in *.deb; do
    dpkg-deb -x "$deb" /tmp/tess_extract/ 2>/dev/null
done

# Step 3: Copy files
cp /tmp/tess_extract/usr/bin/tesseract "$BINDIR/"
cp /tmp/tess_extract/usr/lib/x86_64-linux-gnu/*.so* "$LIBDIR/"
find /tmp/tess_extract/usr/share/tesseract-ocr -name "*.traineddata" \
    -exec cp {} "$TESSDIR/" \; 2>/dev/null

# Step 4: Verify
export LD_LIBRARY_PATH="$LIBDIR"
export TESSDATA_PREFIX="$TESSDIR"
export PATH="$BINDIR:$PATH"

echo "=== Verification ==="
tesseract --version
echo "---"
tesseract --list-langs
```

## Env Setup (add to ~/.bashrc or ~/.zshrc)

```bash
export LD_LIBRARY_PATH="$HOME/.local/lib"
export TESSDATA_PREFIX="$HOME/.local/share/tessdata"
export PATH="$HOME/.local/bin:$PATH"
```

## Test with a sample image

```python
import os
os.environ['LD_LIBRARY_PATH'] = os.path.expanduser('~/.local/lib')
os.environ['TESSDATA_PREFIX'] = os.path.expanduser('~/.local/share/tessdata')
os.environ['PATH'] = f"{os.path.expanduser('~')}/.local/bin:" + os.environ.get('PATH', '')

import pytesseract
pytesseract.pytesseract.tesseract_cmd = os.path.expanduser('~/.local/bin/tesseract')

from PIL import Image
text = pytesseract.image_to_string(Image.open('test.png'), lang='chi_sim+eng')
print(text)
```

## Adding More Languages

**Fastest method** — Debian packages (same no-sudo approach):

```bash
apt download tesseract-ocr-eng              # English
apt download tesseract-ocr-chi-tra          # Chinese Traditional
apt download tesseract-ocr-jpn              # Japanese
apt download tesseract-ocr-kor              # Korean
apt download tesseract-ocr-fra              # French
apt download tesseract-ocr-deu              # German
# Then extract and copy same way:
dpkg-deb -x tesseract-ocr-eng*.deb /tmp/tess_extract/
cp /tmp/tess_extract/usr/share/tesseract-ocr/*/tessdata/*.traineddata "$TESSDIR/"
```

This is **much faster** than downloading from GitHub raw (~2 seconds vs potential timeouts).

**Alternative** — GitHub tessdata repo (if Debian package unavailable):
```bash
curl -sL -o "$TESSDIR/eng.traineddata" \
  "https://github.com/tesseract-ocr/tessdata/raw/main/eng.traineddata"
```
Note: GitHub raw downloads can be slow or time out. Prefer Debian packages when available.

## Known Limitations

- Only Chinese Simplified (`chi_sim`) included by default from `apt download tesseract-ocr`
- Other languages via `apt download tesseract-ocr-<code>` (see above)
- Must set `LD_LIBRARY_PATH` before any call — this is flagged as a security risk by some tools
- Only tested on x86_64 (amd64); ARM would need different .deb package names
- `apt download` requires network access to the Ubuntu archive
- tesseract --list-langs shows available languages; use with `-l chi_sim+eng` for multi-language OCR

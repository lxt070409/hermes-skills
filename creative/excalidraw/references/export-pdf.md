# Excalidraw → PDF Export Reference

## Toolchain

| Step | Tool | Source |
|------|------|--------|
| .excalidraw → PNG/SVG | `@moona3k/excalidraw-export` v0.2.1 | npm |
| PNG → PDF | `img2pdf` v0.6.3 | PyPI (via uv) |

## Exact Commands (reproducible)

```bash
# Step 1: Export to PNG at 3x scale
npx @moona3k/excalidraw-export /path/to/file.excalidraw --scale 3 -o /tmp/output.png

# Step 2: Install img2pdf and convert
uv pip install img2pdf
uv run python3 -c "
import img2pdf
with open('/tmp/output.png', 'rb') as f:
    pdf_bytes = img2pdf.convert(f.read())
with open('/path/to/output.pdf', 'wb') as f:
    f.write(pdf_bytes)
"
```

## Verified on

- Ubuntu 24.04 (WSL2)
- Node.js v22.22.3
- Python 3.11.15 (uv-managed)
- Excalidraw files with CJK text, decorative shapes, colored rectangles, dashed lines

## Edge Cases

### Empty `files` property in excalidraw JSON
Some exported excalidraw files reference embedded images via `fileId` but have an empty `"files": {}` property. The export tool silently skips these; exported PNG shows only the vector elements. No error — just a blank spot where the image would be.

### Alpha channel in PNG
`img2pdf` warns: "Image contains an alpha channel. Computing a separate soft mask (/SMask) image to store transparency in PDF." This is normal and produces a correct PDF.

### CJK font rendering
`@moona3k/excalidraw-export` renders CJK text (Chinese, Japanese, Korean) correctly without font configuration. The exported PNG includes all CJK characters as rendered by the Excalidraw renderer's default fonts.

### File too large for single read
For files >5K lines (like the 6307-line diagram in this session), `img2pdf` handles the full PNG image without issues since the PNG is already rasterized.

## Why not other tools

| Tool | Result |
|------|--------|
| `excalidraw-cli` v0.0.2 | Only exports to shareable URL, not to image files |
| `ffmpeg` | Cannot produce PDF from single image (muxer error) |
| `@excalidraw/excalidraw` | React component, not a CLI |
| `convert` (ImageMagick) | Not installed by default; requires apt install |

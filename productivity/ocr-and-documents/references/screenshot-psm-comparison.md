# Screenshot OCR — Multi-PSM Comparison Technique

## Context

When OCRing a UI screenshot (game dialog, error popup, Steam overlay), single-PSM extraction often misses text. Different PSM modes interpret the page layout differently, and comparing them reveals content that any single mode would miss.

## Source Session

P5R Steam popup debugging (Goldberg emulator 1.89 WIP). The screenshot was a 785×264 PNG dialog from Steam showing Chinese text about "first launch go online." PSM 3 (auto) gave a cleaner reading of the body text; PSM 6 (uniform block) was slightly worse but still readable. Comparing both confirmed the full message.

## Workflow

```bash
export LD_LIBRARY_PATH="$HOME/.local/lib:$LD_LIBRARY_PATH"
export TESSDATA_PREFIX="$HOME/.local/share/tessdata"
export PATH="$HOME/.local/bin:$PATH"

# Batch OCR with all relevant PSM modes
for psm in 3 4 6 7 11; do
    echo "===== PSM $psm ====="
    tesseract /path/to/screenshot.png stdout -l chi_sim+eng --psm "$psm" 2>/dev/null
    echo ""
done
```

## PSM Quick Reference

| Mode | Name | Best For | Notes |
|------|------|----------|-------|
| 3 | Fully automatic | General docs | Default; good first try |
| 4 | Single column | Clean dialogs | Less noise than 3 |
| 6 | Uniform block | Console/UI | Assumes one font/size |
| 7 | Single line | Titles/bars | Fast, minimal |
| 11 | Sparse text | Overlays/noisy bg | Good fallback |

## Tips

- Always `echo "=== PSM $psm ==="` before each result so you know which mode produced what.
- Redirect OCR output to files and `diff` them to spot what each mode caught vs missed.
- If the image has mixed CJK + Latin text, always use `-l chi_sim+eng` (or equivalent dual-language flag). Single-language mode drops the other script entirely.
- Pre-scaling the image (convert to JPEG, check dimensions with PIL) helps disambiguate format-related failures from actual OCR quality issues.

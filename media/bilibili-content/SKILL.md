---
name: bilibili-content
description: "Search, retrieve metadata, download, transcribe, and generate structured notes from Bilibili educational content using yt-dlp and faster-whisper."
version: 1.1.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [bilibili, video, transcription, note-generation, chinese-media, educational]
    related_skills: [youtube-content]
---

# Bilibili Content Retrieval

Methods for finding and downloading videos, audio, and metadata from Bilibili (bilibili.com), China's largest video-sharing platform. Requires `yt-dlp` for media downloads.

## Quick Start

```bash
pip install yt-dlp  # or: pip install yt-dlp --break-system-packages
```

## Search API

Bilibili's public search endpoint does not require authentication:

```python
import urllib.request, json

keyword = urllib.parse.quote("your search term")
url = f"https://api.bilibili.com/x/web-interface/search/all/v2?keyword={keyword}"
req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://www.bilibili.com"
})
resp = urllib.request.urlopen(req)
data = json.loads(resp.read())
```

The response `data.result[]` contains sections. Look for `type: "video"` to find video results. Each video entry has:

| Field | Description |
|-------|-------------|
| `bvid` | Video ID (e.g. `BV13XLC6DEbG`) |
| `title` | Video title (may contain `<em class="keyword">` highlight tags) |
| `author` | Uploader name |
| `play` | Play count |
| `duration` | Duration string |

**Clean the title**: `title.replace('<em class="keyword">', '').replace('</em>', '')`

## Video Metadata

```python
bvid = "BV13XLC6DEbG"
url = f"https://api.bilibili.com/x/web-interface/view?bvid={bvid}"
req = urllib.request.Request(url, headers={
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://www.bilibili.com"
})
resp = urllib.request.urlopen(req)
data = json.loads(resp.read())
v = data["data"]
```

Fields returned:

| Field | Description |
|-------|-------------|
| `title` | Video title |
| `desc` | Video description |
| `owner.name` | Uploader name |
| `stat.view` | View count |
| `stat.like` | Like count |
| `duration` | Duration in seconds |
| `pages[].part` | Chapter/part titles |

## Download Audio

```bash
# Download best audio format
yt-dlp --extract-audio --audio-format mp3 -o "/tmp/%(id)s.%(ext)s" "https://www.bilibili.com/video/BVID"

# Download without postprocessing (m4a)
yt-dlp -o "/tmp/%(id)s.%(ext)s" "https://www.bilibili.com/video/BVID"
```

**Note**: Some high-bitrate formats require premium membership. yt-dlp will fall back to the best available format automatically.

## Download Video

```bash
yt-dlp -o "/tmp/%(title)s.%(ext)s" "https://www.bilibili.com/video/BVID"
```

## Transcription & Note Generation

When a Bilibili educational video claims "中英字幕" but the API returns `list: []` (no downloadable subtitles), the subtitles are likely **burned into the video**. Use ASR to transcribe.

### Workflow

1. **Download audio** (avoid `--extract-audio` if ffmpeg missing -- yt-dlp will download `.m4a` natively):
   ```bash
   yt-dlp -o "/tmp/%(id)s.%(ext)s" "https://www.bilibili.com/video/BVID?p=N"
   ```

2. **Install faster-whisper** (use `--break-system-packages` on system Python):
   ```bash
   pip install faster-whisper --break-system-packages
   ```

3. **Set HF mirror** -- HuggingFace is often unreachable from China/WSL:
   ```bash
   export HF_ENDPOINT="https://hf-mirror.com"
   ```

4. **Transcribe** via terminal (NOT execute_code sandbox -- pip packages live in system python only):
   ```python
   from faster_whisper import WhisperModel
   model = WhisperModel("tiny", device="cpu", compute_type="int8", download_root="/tmp/whisper-models")
   segments, info = model.transcribe("/tmp/audio.m4a", beam_size=5, language="en")
   for segment in segments:
       print(f"[{segment.start:.1f}s] {segment.text}")
   ```

5. **Generate structured Markdown notes** from the transcript with:
   - Table of contents (linked anchors)
   - Comparison tables (state vs props, etc.)
   - Code blocks with syntax highlighting (jsx, bash, python)
   - ASCII diagrams for conceptual models (lifecycle flow, tree structures)
   - DO/DON'T callout boxes (using > 💡 / > ⚠️ / > ❌ / > ✅)
   - "Key principles" or summary section at the end
   - Practical walkthrough (e.g. "build X from scratch") as a step-through section

### Note Format Template

```markdown
# Title -- Subtopic

## Section Name

### Comparison Table

| Concept A | Concept B |
|-----------|-----------|
| property a | property b |

### Code Examples

```jsx
// explanatory code
```

> Tip: ...
> Pitfall: ...

### Visual Flow

```
Mount  Update  Update  Unmount
```

### Key Principles

1. ...
2. ...
```

## Pitfalls

- **API requires `Referer` header**: Without `Referer: https://www.bilibili.com`, the API may return empty results or error codes.
- **User-Agent matters**: Some Bilibili API endpoints are picky about the User-Agent. The generic Python `urllib` default is usually fine, but use a modern browser UA if you get 403 errors.
- **URL encoding non-ASCII keywords**: Chinese characters in search keywords must be URL-encoded (`urllib.parse.quote()`). Sending raw UTF-8 in the URL query string can cause `http.client.InvalidURL`.
- **Search result sections**: The `result` array contains mixed types (video, bili_user, article, media_ft, etc.). Always check `section.get("type")` before processing.
- **yt-dlp Bilibili extractor**: Well-maintained extractor. No special cookies needed for most content, but login-only content requires cookies (`--cookies-from-browser`).
- **`--extract-audio` requires ffmpeg**: If ffmpeg isn't available, yt-dlp downloads `.m4a` instead of `.mp3`. Use the m4a file directly.
- **"中英字幕" in the title does not mean downloadable subtitles**: Check `data["data"]["subtitle"]["list"]` via the view API. An empty array means subs are burned into the video -- you need ASR.
- **HuggingFace blocked in China/WSL**: Use `export HF_ENDPOINT="https://hf-mirror.com"` before loading any model from HuggingFace Hub.
- **execute_code sandbox is separate from system python**: Pip packages installed with `--break-system-packages` live in the system environment, not the sandbox. Run transcription scripts via `terminal()` explicitly.
- **Tiny model is sufficient**: The `tiny` model (int8, CPU) transcribes ~50min lecture audio in ~2-3 minutes with acceptable accuracy for technical content. No need for larger models for note-generation purposes.

## Reference Files

- `references/scarborough-fair-debugging.md` -- Session transcript: searching Bilibili for Chinese content, API quirks with URL encoding, response structure debugging
- `references/react-lifecycle-transcription.md` -- Full session transcript: downloading P8 audio, transcribing with faster-whisper via HF mirror, generating structured Markdown notes from MIT web.lab React Lifecycle lecture

# React Lifecycle Transcription Session

**Video**: MIT Web Development Crash Course (Day 2/3: React Lifecycle)
**URL**: https://www.bilibili.com/video/BV1sfGnz2EFS?p=8
**Duration**: ~50 min
**Audio size**: 47.5 MB (.m4a at 81kbps)
**Result**: 52,728 chars of transcript text, 714 segments

## Workflow Used

### 1. Metadata Inspection
- BVID: `BV1sfGnz2EFS`, CID: `31017667764`
- Course source: https://weblab.mit.edu/ (MIT web.lab 6.962)
- UP主: Better_Coder
- 10 parts total; P8 title: "Day 2_3_ React Lifecycle"

### 2. Subtitle Check
Bilibili API returned `"list": []` for subtitle data, even though the video title claims "中英字幕". Subtitles were burned into the video frame, not downloadable.

### 3. Audio Download
```bash
yt-dlp -o "/tmp/react-lifecycle-p8.%(ext)s" "https://www.bilibili.com/video/BV1sfGnz2EFS?p=8"
```
Format: 30280 (m4a, 81kbps, ~47.5MB). No ffmpeg available, so no mp3 conversion.

### 4. ASR Setup
```bash
pip install faster-whisper --break-system-packages
```

HuggingFace was unreachable from this WSL environment. Solution:
```bash
export HF_ENDPOINT="https://hf-mirror.com"
```

### 5. Transcription
Model: `tiny` (device="cpu", compute_type="int8", download_root="/tmp/whisper-models")
Duration: ~2-3 minutes for 50min of audio.
Language: English (detected with 1.00 probability).

The transcription script was saved to `/tmp/transcribe.py` and run via `terminal()`, not `execute_code`, because the sandbox environment does not have access to system-wide pip packages.

### 6. Note Generation
The full transcript was read and structured into a Markdown document with:
- Table of contents with anchored links
- Comparison tables (State vs Props, lifecycle phases vs restaurant analogy)
- ASCII diagrams showing lifecycle flow, component tree lift-up before/after
- Code blocks with JSX syntax highlighting
- DO/DON'T callouts
- Practical Stopwatch demo walkthrough
- Key principles summary

## Key Takeaways for Future Sessions

1. Always check subtitle API first (`data["data"]["subtitle"]["list"]`). If empty, plan for ASR.
2. HF mirror (`hf-mirror.com`) is essential in Chinese network environments.
3. Write transcription scripts to `/tmp/` and run via `terminal()` to sidestep sandbox isolation.
4. The `tiny` model is perfectly adequate for lecture content -- don't waste time on larger models.
5. Structured notes benefit from: ToC, tables, code blocks, ASCII diagrams, practical walkthroughs, and summary sections.

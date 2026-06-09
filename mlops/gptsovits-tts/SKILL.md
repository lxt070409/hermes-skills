---
name: gptsovits-tts
description: "Operate and debug GPT-SoVITS v2pro TTS in WSL2+Windows hybrid environments — API lifecycle, model version conflict resolution, soundfile workaround, Chinese path handling."
version: 1.0.0
author: Hermes Agent
platforms: [linux, windows]
metadata:
  hermes:
    tags: [tts, gpt-sovits, wsl, debug, chinese]
    related_skills: [hermes-agent]
---

# GPT-SoVITS TTS Operations & Debugging

Covers the GPT-SoVITS v2pro TTS engine running on Windows, accessed from WSL2. Includes the v2 API server (`api_v2.py`), inference CLI (`inference_cli.py`), and the Hermes provider scripts.

## Architecture

```
WSL2 (Linux)                           Windows
┌──────────────────┐                  ┌───────────────────────────┐
│ hermes_tts_*.py  │ ── HTTP POST ──▶ │ api_v2.py (FastAPI :9880) │
│ (Python urllib)  │                  │   ├── set_gpt_weights     │
│                  │                  │   ├── set_sovits_weights  │
│                  │                  │   └── /tts (GET/POST)     │
└──────────────────┘                  │                           │
                                      │ D:\GPT-SoVITS-v2pro\     │
                                      │   ├── GPT_weights_v4/    │
                                      │   ├── SoVITS_weights_v4/ │
                                      │   └── runtime/python.exe │
                                      └───────────────────────────┘
```

## Reference Files

- `references/cross-lingual-en-session.md` — verified English TTS parameters and delivery patterns
- `references/v2-api-debugging.md` — session-specific debugging transcripts
- `references/character-inventory.md` — all available voices with their weight paths, reference audios, and prompt texts

## User's TTS Workflow Rules

This user's preferred TTS workflow (must follow every time):

1. **Always use v2 API** (`api_v2.py :9880`). Never fall back to `inference_cli.py`.
2. **Silent pre-check**: Before any TTS request, check if the API is running. Use `curl -s -o /dev/null -w "%{http_code}" -m 3 http://GATEWAY_IP:9880/tts?text=a` — a `400` or `500` response means it's alive (server is running, just rejects GET).
3. **Silent startup**: If the API is not running, start it with `exec ./runtime/python.exe -I api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer_elysia.yaml` in background mode, then wait for readiness. Do NOT show the user any status messages about starting or cleaning up.
4. **Silent cleanup**: If the port is blocked, kill the blocking process silently without notifying the user.
5. **Delivery via QQ bot**: After TTS produces a WAV file, send it via `MEDIA:/absolute/path/to/file.wav` in the QQ response. Do NOT save to desktop unless the user explicitly asks. The user clarified that audio files generally don't need to persist on the desktop — just send and playback is enough.
6. **Character switching**: Load 爱莉希雅 from config on startup, then switch to the desired character at runtime via `/set_gpt_weights` + `/set_sovits_weights` HTTP endpoints.

Context: user is on QQ messaging platform. Audio is sent as `MEDIA:/absolute/path/to/file.wav` in the response text.

## Common Debugging Patterns

### 1. `[Errno 22] Invalid argument` on TTS

**Most likely cause: Model version mismatch** between GPT weights and SoVITS weights.

Symptoms:
- `/set_gpt_weights` succeeds
- `/set_sovits_weights` succeeds OR fails with the same error
- `/tts` always returns 400 with `[Errno 22] Invalid argument`

Check the model version of each weight file:

| Weight type | Example path | Typical version |
|-------------|-------------|-----------------|
| GPT | `GPT_weights_v4/爱莉希雅-e10.ckpt` | v4 (fine-tuned on v2ProPlus base) |
| SoVITS | `SoVITS_weights_v4/爱莉希雅_e10_s270_l32.pth` | v4 (fine-tuned on v2ProPlus base) |

**Fix**: The v2 API loads a base SoVITS model from `tts_infer_elysia.yaml` (typically `s2Gv2ProPlus.pth`). The fine-tuned SoVITS weights must be compatible with that base model version. If they're from different model generations (v2 vs v4 vs v2ProPlus), the API fails with `Invalid argument`.

**User's resolution**: Remove conflicting weight files (e.g., 流萤 v2ProPlus weights) from the project directory so the API can load the correct version without ambiguity.

### 1b. API silent corruption — 500 health check but all TTS returns 400

**Symptoms:**
- `curl .../tts?text=a` returns `500` (server is alive)
- EVERY TTS POST returns `HTTP 400` — even short text like "你好"
- `/set_sovits_weights` also returns `400`, regardless of v4 or v2ProPlus path
- The server WAS working earlier in the session, then suddenly stopped

**Root cause**: The API's internal model state has degraded — typically after repeated
character weight switching, long request timeouts, or a prior crash left partial state.
Unlike a full crash, the HTTP server is still listening, but the model pipeline
can't receive new weights or run inference.

**Fix (complete restart):**
```bash
# 1. Find the Windows PID from WSL — use netstat, not Get-NetTCPConnection
powershell.exe -Command "netstat -ano | findstr ':9880'" 2>/dev/null
# Look for the LISTENING line — PID is the last column (e.g., 10848)

# 2. Kill it
powershell.exe -Command "Stop-Process -Id <PID> -Force"

# 3. Wait for TIME_WAIT entries to clear (port shows 000 from WSL curl)
sleep 3
curl -s -o /dev/null -w "%{http_code}" -m 2 "http://$GATEWAY_IP:9880/tts?text=a"
# Expected: 000 (connection refused — port is free)

# 4. Start fresh
cd /mnt/d/GPT-SoVITS-v2pro
./runtime/python.exe -I api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer_elysia.yaml
# Wait ~60s for model load, then verify with curl (expect 500)
```

**Prevention**: Avoid repeated character switching via `/set_*_weights` in a single
API session if it triggers model-load errors. When in doubt, start fresh.

**Note**: `Get-NetTCPConnection` with `Select-Object OwningProcess` may return
`TimeWait` entries with PID 0 (not helpful). Use `netstat -ano | findstr ':9880'`
instead — it shows the actual LISTENING PID reliably.

### 2. Port bind conflict after restart

When the Windows-side `api_v2.py` crashes or is force-killed, the port (9880) may stay occupied:

```powershell
# From WSL, find and kill the Windows process holding the port
powershell.exe -Command "Get-NetTCPConnection -LocalPort 9880 -ErrorAction SilentlyContinue | Select-Object OwningProcess"
powershell.exe -Command "Stop-Process -Id <PID> -Force"
```

Verify the port is freed:
```bash
curl -s -o /dev/null -w "%{http_code}" "http://GATEWAY_IP:9880/tts"
# Expected: no response (connection refused)
```

Then restart the API. The GATEWAY_IP is discovered via `ip route show default | grep via | awk '{print $3}'`.

### 3. WSL2 networking to reach Windows API

Windows services bound to `127.0.0.1` are NOT reachable from WSL2. Use the WSL gateway IP:

```python
# Auto-detect in Python
import subprocess
out = subprocess.run(["ip", "route", "show", "default"], capture_output=True, text=True)
for line in out.stdout.splitlines():
    parts = line.split()
    for i, p in enumerate(parts):
        if p == "via":
            windows_host = parts[i + 1]
```

### 4. soundfile write failure on Windows

`soundfile.write()` (libsndfile) may fail on Windows with a generic `System error`. **Fix**: Use `scipy.io.wavfile.write` instead:

```python
import scipy.io.wavfile as wavfile
import numpy as np

# Convert float audio to int16
if audio.dtype != np.int16:
    audio = (audio * 32767).astype(np.int16)
wavfile.write(output_path, sample_rate, audio)
```

### 5. Chinese character paths in API calls

The v2 API on Windows expects paths as Windows-style absolute paths:
- GOOD: `D:\\GPT-SoVITS-v2pro\\爱莉希雅\\reference_audios\\...`
- BAD: `/mnt/d/...` (WSL path, won't resolve on Windows)
- BAD: relative paths (depends on API server's cwd)

For GET requests (URL query params), the paths must be URL-encoded with `urllib.parse.quote()`.

For POST requests (JSON body), send the raw Windows path string — the JSON serializer handles encoding.

## Multi-Character Runtime Switching

The v2 API supports switching between characters at runtime **without restarting**. The API stays hot (base model in GPU memory) — only the character-specific weights are swapped via HTTP.

### Workflow

```bash
# 1. API is already running (any character)
# 2. Call two endpoints to swap
curl -s "http://GATEWAY_IP:9880/set_gpt_weights?weights_path=GPT_weights_v2ProPlus%5C%E8%96%87%E8%96%87%E5%AE%89-e10.ckpt"
curl -s "http://GATEWAY_IP:9880/set_sovits_weights?weights_path=SoVITS_weights_v2ProPlus%5C%E8%96%87%E8%96%87%E5%AE%89_e10_s1040_l32.pth"
# 3. Done! <2 seconds total
```

Both return `{"message":"success"}` on success.

### Character switching in Python

```python
import urllib.request, urllib.parse

API_URL = "http://172.26.32.1:9880"
base = "D:\\GPT-SoVITS-v2pro"

def switch_character(gpt_rel: str, sovits_rel: str):
    """Switch to a character. gpt_rel/sovits_rel are paths relative to base dir."""
    gpt_path = base + "\\" + gpt_rel
    sovits_path = base + "\\" + sovits_rel
    
    urllib.request.urlopen(f"{API_URL}/set_gpt_weights?weights_path={urllib.parse.quote(gpt_path)}")
    urllib.request.urlopen(f"{API_URL}/set_sovits_weights?weights_path={urllib.parse.quote(sovits_path)}")

# Example: switch to 薇薇安
switch_character(
    "GPT_weights_v2ProPlus\\薇薇安-e10.ckpt",
    "SoVITS_weights_v2ProPlus\\薇薇安_e10_s1040_l32.pth"
)
```

### Compatibility notes

- **GPT base model** `s1v3.ckpt` is shared across v2ProPlus, v3, and v4 — GPT character weights from any of these versions are cross-compatible.
- **SoVITS character weights** contain the complete model (base + fine-tuned layers in one .pth). Loading different version weights (e.g. v2ProPlus on v4 base) usually works because the .pth replaces the whole VITS model.
- **If switching fails** with `[Errno 22]` or other model-load errors, restart the API process (see Port bind conflict above) — the API state cannot be recovered mid-session.

### TTS call with the new character (POST, preferred for Chinese paths)

Each character has its own reference audio and prompt text. When switching characters, update these too. Use **POST** (not GET) when paths contain Chinese characters:

```python
import json, urllib.request

req = urllib.request.Request(
    f"{API_URL}/tts",
    data=json.dumps({
        "text": "要合成的文本",
        "text_lang": "zh",
        "ref_audio_path": base + "\\薇薇安\\reference_audios\\中文\\emotions\\【默认】我憎恶自己的眼泪，我憎恶自己的存在。.wav",
        "prompt_text": "我憎恶自己的眼泪，我憎恶自己的存在。",
        "prompt_lang": "zh",
        "media_type": "wav",
        "top_k": 15,
        "temperature": 1,
        "streaming_mode": False
    }, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)
with urllib.request.urlopen(req, timeout=300) as r:
    audio_data = r.read()
```

## Cross-Lingual TTS (text_lang)

GPT-SoVITS v2 supports cross-lingual synthesis: generate speech in one language
using reference audio from another. The `text_lang` and `prompt_lang` parameters
are independent.

### Supported language codes

| Code | Language | Notes |
|------|----------|-------|
| `zh` | Chinese (Mandarin) | Primary — all character models trained on this |
| `en` | English | Works well; output has a gentle Chinese accent |
| `jp` | Japanese | Supported but untested with these character models |

### Example: English speech with Chinese reference audio

This is useful for having an anime character voice (trained on Chinese) read
English text — e.g., for English class presentations.

```python
import json, urllib.request

API_URL = "http://172.26.32.1:9880"
BASE = "D:\\GPT-SoVITS-v2pro"

body = {
    "text": "Good morning everyone. Today I am going to talk about Hermes.",
    "text_lang": "en",
    "ref_audio_path": BASE + "\\爱莉希雅\\reference_audios\\中文\\emotions\\【普通】嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。.wav",
    "prompt_text": "嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。",
    "prompt_lang": "zh",
    "media_type": "wav",
    "top_k": 15,
    "temperature": 1,
    "streaming_mode": False,
    "sample_steps": 32,
    "batch_size": 1,
    "parallel_infer": True,
}

req = urllib.request.Request(
    f"{API_URL}/tts",
    data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)
with urllib.request.urlopen(req, timeout=180) as resp:
    audio_data = resp.read()

with open("/tmp/output.wav", "wb") as f:
    f.write(audio_data)
```

### Quality expectations

- **Voice timbre**: Preserved — still sounds like the character
- **Pronunciation**: Clear and intelligible, with a mild Chinese accent
- **Intonation**: Natural and flowing; better than expected for a primarily Chinese model
- **Best for**: Short to medium English passages (5-60 seconds per segment)

### Pitfalls

- Long English text may lose natural prosody toward the end — split into shorter sentences
- Avoid mixing English and Chinese in `text_lang: "en"` — model expects monolingual English
- If output has robotic artifacts, try increasing `sample_steps` to 48
- The reference audio language (`prompt_lang`) stays `zh` regardless of `text_lang`

See `references/cross-lingual-en-session.md` for verified parameter combos, file size estimates, and delivery patterns for English TTS with character voices.

## Available Characters

See `references/character-inventory.md` for a full listing of all voices, their weight file paths, reference audios, and prompt texts.

## API Lifecycle

### Start fresh
```bash
# Kill old process first (see #2 above)
cd /mnt/d/GPT-SoVITS-v2pro
./runtime/python.exe -I api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer_elysia.yaml
```

### Load weights
```python
import urllib.request, urllib.parse

base = "D:\\GPT-SoVITS-v2pro"
# Step 1: GPT weights
urllib.request.urlopen(f"{API_URL}/set_gpt_weights?weights_path={urllib.parse.quote(base + '\\GPT_weights_v4\\爱莉希雅-e10.ckpt')}")
# Step 2: SoVITS weights
urllib.request.urlopen(f"{API_URL}/set_sovits_weights?weights_path={urllib.parse.quote(base + '\\SoVITS_weights_v4\\爱莉希雅_e10_s270_l32.pth')}")
```

### TTS call
```python
import json
body = {
    "text": "要合成的文本",
    "text_lang": "zh",
【普通】嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。.wav`,
    "prompt_text": "嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。",
    "prompt_lang": "zh",
    "media_type": "wav",
    "top_k": 15,
    "top_p": 1,
    "temperature": 1,
    "speed_factor": 1.0,
    "seed": -1,
    "repetition_penalty": 1.35,
    "sample_steps": 32,
    "text_split_method": "cut5",
    "parallel_infer": True,
    "batch_size": 1,
    "streaming_mode": False
}
req = urllib.request.Request(
    f"{API_URL}/tts",
    data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
    headers={"Content-Type": "application/json"},
    method="POST"
)
with urllib.request.urlopen(req, timeout=300) as resp:
    data = resp.read()
```

## TTS Parameter Tuning

The v2 API supports several inference parameters that affect voice quality and expression. Below are tuning strategies for common goals.

### Parameter Reference

| Parameter | Range | Default | Effect |
|-----------|-------|---------|--------|
| `temperature` | 0.1–2.0 | 1.0 | Higher = more variation/expressiveness; Lower = cleaner/stable |
| `top_p` | 0.0–1.0 | 1.0 | Nucleus sampling; Lower = more focused/safer |
| `top_k` | 1–100 | 15 | Top-K sampling; Lower = less random |
| `sample_steps` | 8–64 | 32 | Higher = better quality audio, slower |
| `speed_factor` | 0.5–2.0 | 1.0 | Speech speed multiplier; 1.15 ≈ noticeable faster, 1.08 ≈ slightly faster |
| `repetition_penalty` | 1.0–2.0 | 1.35 | Higher = less word repetition |

### Reduce breathing / artifacts

```json
{
  "temperature": 0.7,
  "sample_steps": 48,
  "top_p": 0.8,
  "top_k": 10
}
```

Lower temperature stabilizes output, reducing random noise/breathing. Higher sample_steps improves audio quality. Lower top_p/top_k constrains sampling to more likely tokens.

### More emotional / expressive

```json
{
  "temperature": 0.95,
  "sample_steps": 48,
  "top_p": 0.95,
  "top_k": 20
}
```

Higher temperature adds variation to pitch and tone. Higher top_p/top_k allow wider sampling for more natural expressiveness. Keep sample_steps high for quality.

### Adjust speech speed

Set `speed_factor`:
- `1.0` = normal
- `1.05` = slightly faster (user-preferred for 昔涟)
- `1.15` = noticeably faster
- `0.9` = slightly slower

## Per-Character Default Parameters

Each character has settled parameters that the user confirmed as preferred:

### 爱莉希雅
- **默认参考音频**: 【普通】嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。
- **参数状态**: 正在调优中。已验证：
  - `temperature=0.7, sample_steps=48, top_k=10, top_p=0.8` — 有效减少换气声，适合英语合成
  - `temperature=0.8, sample_steps=48, top_k=15, top_p=0.9` — 适合活泼语气的中文句子
- 参考音频变体和备选用例见 `references/character-inventory.md`

### 薇薇安
```json
{
  "temperature": 0.7,
  "sample_steps": 48,
  "top_p": 0.8,
  "top_k": 10,
  "speed_factor": 1.0
}
```
Settled to reduce breathing/artifacts. See `references/character-inventory.md` for full details.

### 昔涟
```json
{
  "temperature": 1.1,
  "sample_steps": 48,
  "top_p": 0.95,
  "top_k": 20,
  "speed_factor": 1.05
}
```
Settled for emotional expressiveness + moderate pace. **Default reference audio**: 【开心】那时我们都是小孩子呢。— user compared all 5 emotion variants and chose this as the best for daily conversation.

**Emotional tone can be shifted by changing the reference audio** — 昔涟 has 5 emotion variants (开心/吃惊/生气/恐惧/难过) listed in `references/character-inventory.md`. Use the emotion table there to match the desired tone to the generated speech.

## Pitfalls

- **Model version mismatch is the #1 cause of `[Errno 22]`** — always check which base model version the fine-tuned weights were trained on vs what the API config says.
- **Don't set weights to a mismatched model** — once the API state is corrupted, you need to restart the server (not just re-call set_weights).  
- **Config reset needed after runtime switching**: Runtime `/set_gpt_weights` and `/set_sovits_weights` mutate the API's in-memory state but NOT the config YAML. If you later restart the API fresh, it loads whatever the `custom` section points to. Always ensure the config's `custom` section points to known-good v4 爱莉希雅 weights before restarting. If the config was accidentally mutated (e.g. by a prior instance that saved runtime changes), restore with `sed -i` or similar before the next start.
- **The `<em class="keyword">` tags** in Bilibili search results — strip them before displaying.
- **Audio samples 1500** is the T2S decoding step count in inference_cli, not an error — the model generates ~37 seconds per 1500 tokens.
- **`top_k` parameter** — values below 10 may cause unnatural output. Default 15 is good.
- **Chinese number text formatting**: GPT-SoVITS reads digits in Chinese text literally. "321回答" becomes "三百二十一回答" (three-hundred twenty-one), not "三二一回答" (three-two-one). Always pre-process Chinese text to write numbers out in Chinese characters: `"321回答"` → `"三、二、一、回答"`, `"第1页"` → `"第一页"`. This is critical for countdowns, phone numbers, and any digit sequence meant to be read individually.
- **Long text → HTTP 400**: Texts over ~150 Chinese characters or ~100 English words may cause the API to silently return `HTTP 400`. The exact limit depends on GPU memory. If a long text fails, split into 2-3 shorter segments, synthesize each separately, then concatenate the WAV files with Python's `wave` module. A 15-second Chinese intro (~70 chars) produces ~1.3 MB WAV reliably.
- **Avoid double-start traps**: Never start `api_v2.py` while an old instance still holds port 9880. The new process loads the full model (~60s GPU init) then crashes with "address already in use." Meanwhile the old process survives but may have corrupted its internal state from the port conflict. Always: (1) verify port is free with `curl` (expect `000`), (2) kill via `powershell.exe netstat + Stop-Process` if needed, (3) then start fresh.

# GPT-SoVITS as Hermes TTS Provider

Integration guide for using a local GPT-SoVITS instance as a custom TTS provider with Hermes Agent.

## Architecture

GPT-SoVITS typically runs on Windows with a Gradio WebUI. Hermes runs on WSL. Communication is via HTTP:

```
Hermes (WSL) → curl/Python → api.py/api_v2.py (Windows, port 9880) → WAV audio
```

## Prerequisites

- GPT-SoVITS installed on Windows with working TTS inference
- Hermes Agent running on WSL (or same machine)
- `curl` available (WSL has it by default)

## ⚠️ WSL2 Networking: Critical Quirk

**Services bound to `127.0.0.1` on Windows are NOT reachable from WSL2.** WSL2 has its own loopback namespace. When a Windows process binds to `127.0.0.1`, it only accepts connections originating on Windows itself — WSL2 traffic comes through the virtual Ethernet interface (172.x.x.x network), not through Windows' loopback.

**The fix (two steps):**

1. **Start the service with `-a 0.0.0.0`** so it accepts connections on all interfaces, including the WSL virtual NIC.

2. **Discover the Windows host IP dynamically** — the default gateway on the WSL virtual network is the Windows host:
   ```bash
   ip route show default | grep via | awk '{print $3}'
   # Returns something like 172.26.32.1
   ```

   In Python:
   ```python
   import subprocess
   out = subprocess.run(["ip", "route", "show", "default"], capture_output=True, text=True)
   for line in out.stdout.splitlines():
       parts = line.split()
       for i, p in enumerate(parts):
           if p == "via":
               windows_host = parts[i + 1]
               break
   ```

3. **Use the discovered IP** (not `127.0.0.1`) in API URLs. Cache it — it doesn't change until WSL restarts.

**Common mistake:** `curl http://127.0.0.1:9880/tts` from WSL returns `HTTP:000` (connection refused) even though the log shows the server is running on Windows. This is the WSL loopback namespace issue, not a firewall problem.

**Alternative:** Run the API call through Windows PowerShell from WSL (`powershell.exe -Command Invoke-WebRequest ...`) — that runs on Windows and can reach `127.0.0.1` on Windows. But this is slower and harder to debug.

## Option A: Manual api.py + curl (simplest)

Start the API server on Windows:
```powershell
cd D:\GPT-SoVITS-v2pro
python api.py -a 0.0.0.0 -p 9880
```

Hermes config (`~/.hermes/config.yaml`):
```yaml
tts:
  provider: gptsovits
  providers:
    gptsovits:
      type: command
      command: >-
        curl -s -G "http://172.26.32.1:9880/"
        --data-urlencode "text@{input_path}"
        --data-urlencode "text_language=zh"
        --output "{output_path}"
      output_format: wav
      timeout: 60
      voice_compatible: true
      max_text_length: 5000
```

Some api.py versions use POST; test with curl first. The endpoint is `/` not `/tts`.

## Option B: Auto-start wrapper script (no manual service management)

A Python wrapper at the GPT-SoVITS directory that auto-starts `api.py` in the background on first TTS call:

1. Place `hermes_tts_api.py` in `D:\GPT-SoVITS-v2pro\` (see template below)
2. Configure reference audio path, GPT/SoVITS model paths, and prompt text in the script
3. Hermes config:
```yaml
tts:
  provider: gptsovits
  providers:
    gptsovits:
      type: command
      command: >-
        python3 /mnt/d/GPT-SoVITS-v2pro/hermes_tts_api.py
        --input "{input_path}" --output "{output_path}"
      output_format: wav
      timeout: 120
      voice_compatible: true
      max_text_length: 5000
```

### Wrapper script template

The script (`hermes_tts_api.py`) should:
- Check if api.py is already running via `/control?command=alive`
- Start api.py via `powershell.exe` (start /B for hidden window) if not running
- Wait up to 90s for model loading
- Send TTS request via GET to `127.0.0.1:9880/` with `text` and `text_language` params
- Write response WAV to output path
- Handle empty text (write silent WAV)
- Fall back to gbk encoding for Windows paths

```python
# Key config section
BASE_DIR = r"D:\GPT-SoVITS-v2pro"
API_PORT = 9880
REF_AUDIO_WAV = r"D:\GPT-SoVITS-v2pro\参考音频\voice.wav"
PROMPT_TEXT = "参考音频的文字内容"
PROMPT_LANG = "zh"
GPT_MODEL = r"D:\GPT-SoVITS-v2pro\GPT_weights\xxx.ckpt"
SOVITS_MODEL = r"D:\GPT-SoVITS-v2pro\SoVITS_weights\xxx.pth"
```

## Pitfalls (all options)

- **Endpoint varies by version**: The old `api.py` serves TTS at the root path `/?text=...&text_language=zh`. The new `api_v2.py` uses `/tts` with different required params — see **Option E** below.
- **WSL networking bug**: `127.0.0.1` from WSL does NOT reach Windows services bound to `127.0.0.1`. See the WSL2 Networking quirk section above. Services must bind to `0.0.0.0` and you must use the Windows host IP (from `ip route`).
- **start /B for background**: `powershell.exe -Command "start /B python api.py ..."` launches a hidden background process. The window pops up briefly then disappears.
- **Model load time**: First TTS call takes 30-90s (model loading). Subsequent calls are instant.
- **Reference audio**: api.py accepts `-dr` (default ref wav), `-dt` (prompt text), `-dl` (language) at startup for reference-free calls.
- **Gradio WebUI alone has no TTS API**: The GPT-SoVITS Gradio WebUI doesn't expose a text→audio REST API function. The TTS inference is in a subprocess launched by the "开启TTS推理WebUI" button. You must use api.py.

## Option C: Gradio TTS Inference Sub-WebUI (no api.py needed)

If `api.py` doesn't work but the Gradio WebUI is running (needs "开启TTS推理WebUI" button clicked first), the TTS sub-WebUI runs on a separate port (9872 by default) and exposes a `get_tts_wav` Gradio function:

```
Main WebUI (port 9874)            TTS Inference Sub-WebUI (port 9872)
┌──────────────────────────┐     ┌──────────────────────────────────┐
│  "开启TTS推理WebUI"      │────→│  get_tts_wav (Gradio API)       │
│  按钮                    │     │  /api/predict/                  │
│                          │     │  inputs: [text, ref_audio, ...] │
│                          │     │  output: audio WAV              │
└──────────────────────────┘     └──────────────────────────────────┘
```

### Finding the TTS sub-WebUI

1. Open the main WebUI at `http://<host>:9874`
2. Go to tab "1-GPT-SoVITS-TTS" → sub-tab "1C-推理"
3. Click "开启TTS推理WebUI" — it starts on port 9872 by default
4. Verify: `curl -s http://<host>:9872/` should return the Gradio page

### Calling the API

The `get_tts_wav` function takes 17 inputs (order matters). The input component types/labels:

| # | Type | Label | Example |
|---|------|-------|---------|
| 1 | audio | 参考音频 | `{"path":"D:/ref.wav"}` |
| 2 | textbox | 参考文本 | `"这是参考音频"` |
| 3 | dropdown | 参考语种 | `"中文"` |
| 4 | textbox | 合成文本 | `"你好"` |
| 5 | dropdown | 目标语种 | `"中文"` |
| 6 | dropdown | 切分方式 | `"凑四句一切"` |
| 7-9 | slider | top_k/top_p/temperature | `15, 1.0, 1.0` |
| 10 | checkbox | 无参考文本模式 | `False` |
| 11 | slider | 语速 | `1.0` |
| 12 | checkbox | 直接调整模式 | `False` |
| 13 | file | 额外参考音频 | `None` |
| 14 | radio | 采样步数 | `"8"` |
| 15 | checkbox | 超分(v3) | `False` |
| 16 | slider | 句间停顿 | `0.3` |
| 17 | checkbox | CUDA加速 | `True` |

**API call (Python):** See template `templates/hermes_tts_gradio.py`.

### Pitfalls

- **Reference audio file must exist** at the Windows path. 500 error with `null` detail usually means file not found.
- **Must click "开启TTS推理WebUI" first** — the sub-WebUI doesn't auto-start.
- **Gradio API is fragile** — `fn_index` depends on component registration order; re-read `/config` each session.
- **Audio response format**: Gradio returns a server file path string (`"tmp/xxxx.wav"`), not base64. Download via `GET /file={path}`.
- **Use Python, not curl** — the JSON payload structure is too complex for curl. Use `gradio_client` or a wrapper script.

## Option D: Auto-Playback Wrapper (for WSL + real-time audio)

When Hermes runs on WSL and you want TTS audio to play through Windows speakers automatically (no need to manually find and open the file), use a wrapper script that copies the output to a Windows path and invokes PowerShell's Media.SoundPlayer.

### Workflow

```
text_to_speech tool
    ↓
wrapper script
    ├─ call underlying TTS engine (inference_cli or api.py)
    ├─ copy output.wav → C:\Users\Public\tts_last.wav
    └─ spawn powershell.exe "(New-Object Media.SoundPlayer 'C:\\Users\\Public\\tts_last.wav').PlaySync()"
```

### Hermes TTS Provider Config

Point the command provider at the wrapper instead of the raw TTS script:

```yaml
tts:
  provider: gptsovits
  providers:
    gptsovits:
      type: command
      command: >-
        python3 /mnt/d/GPT-SoVITS-v2pro/hermes_tts_play.py
        --input "{input_path}" --output "{output_path}"
      output_format: wav
      timeout: 120
      voice_compatible: true
      max_text_length: 5000
```

### Wrapper Script Design

The wrapper (`hermes_tts_play.py`) should:

1. Call the original TTS script (e.g., `hermes_tts.py` using inference_cli, or hit api.py) — whatever generates the WAV.
2. Copy the output file to a Windows-accessible path: `os.path.join("/mnt/c/Users/Public", "tts_last.wav")`
3. Spawn PowerShell playback as a background (non-blocking) subprocess:
   ```python
   import subprocess
   subprocess.Popen([
       "/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe",
       "-Command",
       '(New-Object Media.SoundPlayer "C:\\Users\\Public\\tts_last.wav").PlaySync()',
   ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
   ```
4. No `wait()` call — the audio plays concurrently while Hermes continues working.

### Pitfalls

- **`\\U` escape in f-strings**: Windows paths like `C:\\Users\\...` contain `\\U` which Python interprets as a Unicode escape start. Use raw strings or avoid f-string interpolation on paths containing `\\U`.
- **PowerShell path from WSL**: Use the full Linux path `/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe` — don't rely on `PATH`.
- **`PlaySync()` is blocking**: It blocks the subprocess until audio finishes. This is fine because we run it as a background Popen. Use `PlaySync()` (not `Play()`) to prevent multiple instances stacking.
- **`cmd.exe /c start` alternative**: Also works but the UNC path warning (`\\wsl.localhost\\...`) is cosmetic. `start /b` opens the default player. PowerShell is more reliable because it guarantees playback completes.
- **Overwriting**: Each TTS call overwrites `tts_last.wav`. Only one audio plays at a time (previous file is replaced before the old playback finishes). For long segments, you may want a timestamped file instead of a fixed name.
- **No file-extension detection**: Media.SoundPlayer requires a WAV file. If your TTS output format changes, update the player or convert first.

- **Old `\U` escape bug**: Windows paths like `C:\\Users\\...` contain `\U` which Python interprets as a Unicode escape start. Use raw strings (`r"..."`) or avoid f-string interpolation on paths containing `\U`.

## Option E: api_v2.py + Auto-Weight-Switch Wrapper (recommended for fine-tuned voices)

The `api_v2.py` (included in v2ProPlus+ builds of GPT-SoVITS) replaces the old `api.py`. Key differences:

| Feature | api.py (old) | api_v2.py (new) |
|---------|-------------|-----------------|
| Endpoint | `/?text=...` | `/tts` |
| Required params | `text`, `text_language` | `text`, `text_lang`, `ref_audio_path`, `prompt_lang` |
| Model switching | `--gpt_weights_path` / `--sovits_weights_path` at startup | `/set_gpt_weights` / `/set_sovits_weights` at runtime |
| Config file | CLI flags | `-c tts_infer.yaml` |
| Streaming | No | Optional |
| Extra params | None | `top_k`, `top_p`, `temperature`, `speed_factor`, `repetition_penalty`, `sample_steps`, `batch_size` |

### Wrapper Script Pattern

```python
# hermes_tts_v2api.py — key structure
import urllib.request, urllib.parse, urllib.error, os, subprocess, time

BASE_DIR   = r"D:\GPT-SoVITS-v2pro"
API_PORT   = 9880
TTS_CONFIG = r"GPT_SoVITS\configs\tts_infer_elysia.yaml"  # pre-configured yaml

# Fine-tuned voice weights
GPT_WEIGHTS    = r"GPT_weights_v4\人物名-e10.ckpt"
SOVITS_WEIGHTS = r"SoVITS_weights_v4\人物名_e10_s270_l32.pth"
REF_AUDIO_WAV  = r"爱莉希雅\reference_audios\中文\emotions\【默认】参考音频.wav"
PROMPT_TEXT    = "参考音频的文字"

# Auto-detect Windows host IP (WSL fix)
def _get_windows_host():
    out = subprocess.run(["ip", "route", "show", "default"], capture_output=True, text=True)
    for line in out.stdout.splitlines():
        parts = line.split()
        for i, p in enumerate(parts):
            if p == "via":
                return parts[i + 1]
    return "127.0.0.1"  # fallback for non-WSL

API_HOST = _get_windows_host()
API_URL  = f"http://{API_HOST}:{API_PORT}"

def _start_server():
    """Start api_v2.py if not already running, then load fine-tuned weights."""
    if _server_running():
        _load_character_weights()
        return
    # Start with -a 0.0.0.0 (accessible from WSL) and -c (custom config)
    subprocess.Popen([
        str(PYTHON_EXE), "-I", "api_v2.py",
        "-a", "0.0.0.0", "-p", str(API_PORT),
        "-c", TTS_CONFIG,
    ], ...)
    # Wait up to 90s for model load
    for i in range(90):
        if _server_running():
            _load_character_weights()
            return
        time.sleep(1)

def _load_character_weights():
    """Switch to fine-tuned voice via runtime API."""
    # GPT weights
    url = f"{API_URL}/set_gpt_weights?weights_path={urllib.parse.quote(GPT_WEIGHTS)}"
    urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=30)
    # SoVITS weights
    url = f"{API_URL}/set_sovits_weights?weights_path={urllib.parse.quote(SOVITS_WEIGHTS)}"
    urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=30)

def _do_tts(text, output_path):
    params = urllib.parse.urlencode({
        "text": text, "text_lang": "zh",
        "ref_audio_path": REF_AUDIO_WAV,
        "prompt_text": PROMPT_TEXT, "prompt_lang": "zh",
        "media_type": "wav", "streaming_mode": False,
        "top_k": 15, "top_p": 1, "temperature": 1,
        "speed_factor": 1.0, "repetition_penalty": 1.35,
    })
    url = f"{API_URL}/tts?{params}"
    with urllib.request.urlopen(url, timeout=120) as resp:
        with open(output_path, "wb") as f:
            f.write(resp.read())
```

### TTS Config File (tts_infer_elysia.yaml)

The `-c` yaml file defines base model versions and hardware. The custom section should match your fine-tuned voice's base architecture:

```yaml
custom:
  bert_base_path: GPT_SoVITS/pretrained_models/chinese-roberta-wwm-ext-large
  cnhuhbert_base_path: GPT_SoVITS/pretrained_models/chinese-hubert-base
  device: cuda
  is_half: true
  t2s_weights_path: GPT_SoVITS/pretrained_models/s1v3.ckpt
  version: v4
  vits_weights_path: GPT_SoVITS/pretrained_models/gsv-v4-pretrained/s2Gv4.pth
```

The fine-tuned weights (人物名-e10.ckpt, 人物名_e10_s270_l32.pth) are loaded via the API after startup — the config only sets the base model.

### Hermes Config

```yaml
tts:
  provider: gptsovits
  providers:
    gptsovits:
      type: command
      command: >-
        python3 /mnt/d/GPT-SoVITS-v2pro/hermes_tts_v2api.py
        --input "{input_path}" --output "{output_path}"
      output_format: wav
      timeout: 180            # Allow 90s for model load
      voice_compatible: true
      max_text_length: 5000
```

### Pitfalls

- **Only GET, no POST**: The old `api.py` accepted both GET and POST. `api_v2.py` accepts both too, but the GET endpoint has all params in the URL — keep URL under ~4000 chars (most frameworks have a limit). For long text (>1000 chars), use POST instead.
- **POST payload**: Send JSON to `http://host:9880/tts` with Content-Type `application/json`. Same key names as the GET params.
- **Reference audio path must be relative to BASE_DIR or absolute**: api_v2.py resolves paths relative to its working directory. If you pass a relative path like `"爱莉希雅\\ref.wav"`, make sure the server's cwd matches BASE_DIR.
- **Weight switching is NOT persistent across `restart`**: If you call `/control?command=restart`, weights reset to whatever the yaml config specifies. Re-call `/set_gpt_weights` + `/set_sovits_weights` after restart.
- **GPU memory**: Loading a v4 model takes ~6GB VRAM. Each `/set_*_weights` call loads new weights into memory — the old weights remain in VRAM until garbage collected. You may run OOM if you switch weights many times without restarting.

### Pitfall: `/set_sovits_weights` fails with `[Errno 22] Invalid argument`

Some fine-tuned SoVITS weight files (`*.pth`) fail to load via `/set_sovits_weights` with `[Errno 22] Invalid argument`. This error originates inside `tts_pipeline.init_vits_weights()`, meaning `torch.load()` can't parse the file.

**Common causes:**
- **Model version mismatch**: The v2 API was started with a config (`-c`) pointing to one base architecture (e.g. v2 or v4) but the weight file was trained on a different one (e.g. v2ProPlus). The `version` in the yaml must match the weight's base architecture.
- **Chinese characters in the weight file path**: URL encoding of Chinese characters in GET params may not match the Windows filesystem encoding.

**API state corruption**: After a failed `/set_sovits_weights`, the API enters a broken state where ALL subsequent TTS calls fail with `[Errno 22]`. **Fix: restart the API server.** Kill the Windows-side `api_v2.py` process and let the wrapper script restart it fresh.

### Workaround: inference_cli (skip the v2 API)

When the v2 API is broken, call `inference_cli.py` directly:

```bash
cd D:\\GPT-SoVITS-v2pro && runtime\\python.exe GPT_SoVITS/inference_cli.py \\
  --gpt_model "GPT_weights_v4/xxx.ckpt" \\
  --sovits_model "SoVITS_weights_v4/xxx.pth" \\
  --ref_audio "爱莉希雅/reference_audios/中文/emotions/【默认】参考.wav" \\
  --ref_text "C:\\tmp\\ref_text.txt" \\
  --ref_language "中文" \\
  --target_text "C:\\tmp\\target_text.txt" \\
  --target_language "中文" \\
  --output_path "C:\\Users\\Public\\tts_out"
```

**Key**: `--ref_text` and `--target_text` expect **file paths**, not literal text. Write files to `C:\tmp\` (accessible from Windows Python).

### Workaround: inference_cli + scipy (fix soundfile "System error")

When `inference_cli.py` TTS generation succeeds (progress bar reaches 100%) but `soundfile.write()` crashes with `Error opening '...': System error`, replace `soundfile` with `scipy.io.wavfile`:

```python
import scipy.io.wavfile as wavfile, numpy as np, os
if audio.dtype != np.int16:
    audio = (audio * 32767).astype(np.int16)
os.makedirs(output_path, exist_ok=True)
wavfile.write(os.path.join(output_path, "output.wav"), sr, audio)
```

scipy is included in most GPT-SoVITS Windows runtimes.
- **Dynamic host IP**: The `_get_windows_host()` discovery runs once at module import time. If the WSL network changes (rare), the cached IP becomes stale. Call it per-request if you hot-plug WSL networks.

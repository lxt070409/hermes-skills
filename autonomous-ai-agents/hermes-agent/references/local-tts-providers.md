# Local TTS Provider Integration Reference

> How to connect local TTS engines (GPT-SoVITS, Coqui, Kokoro, etc.) to Hermes Agent as custom command providers under `tts.providers.<name>`.

## Architecture

```
Text input → Hermes writes to temp file → {input_path}
  → shell command (curl / python / CLI) → writes audio to {output_path}
  → Hermes reads audio file and delivers to platform
```

No Python code changes needed — everything is configured in `~/.hermes/config.yaml`.

## Prerequisites

1. **Hermes TTS toolset must be enabled**: `hermes tools enable tts` (then `/reset`)
2. **Your TTS engine must be running** and reachable from WSL/localhost
3. **curl** is usually the simplest integration tool

## Probing Pattern: What Kind of TTS Service Is Running?

Before writing the config, probe the service to understand its API shape:

```bash
# 1. Is it running?
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://<host>:<port>/

# 2. Does it have a /tts endpoint?
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://<host>:<port>/tts

# 3. Is it a Gradio WebUI (no REST /tts endpoint)?
curl -s http://<host>:<port>/ | grep -i "gradio\|webui\|TTS" | head -3

# 4. Is api.py running on another port?
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://<host>:9880/tts
```

**Common outcomes:**

| Probe result | What it means | Integration path |
|---|---|---|
| `/tts` returns audio on GET | Standalone API server (e.g. GPT-SoVITS `api.py`) | curl command provider |
| `/tts` returns 404, but main page says "GPT-SoVITS" | Gradio WebUI mode | Check port 9872 — see `references/gptsovits-tts-setup.md` Option C |
| `/` is a Gradio page with `show_api: true` | Gradio app with underlying API | More complex — see Gradio section below |
| `/` is blank/404 but some other port responds | TTS engine on a nonstandard port | Scan ports 9874-9881 |
| Main page shows Gradio, port 9872 also responds | TTS sub-WebUI is running | Direct Gradio API call — see `references/gptsovits-tts-setup.md` Option C |

## GPT-SoVITS: Two Modes

GPT-SoVITS ships with two entry points:

### Mode A: `api.py` (recommended for integration)

Clean REST API, no WebUI overhead.

```bash
# Start on Windows (in GPT-SoVITS directory)
python api.py -a 0.0.0.0 -p 9880

# API shape (GET /tts with query params):
#   text=...         → text to speak
#   text_lang=...    → zh, en, jp, kr, etc.
#   ref_audio_path=... → reference audio for voice cloning
#   prompt_text=...  → transcript of reference audio
#   prompt_lang=...  → language of reference
# Returns: WAV audio binary
```

**Hermes config:**

```yaml
tts:
  provider: gptsovits-api
  providers:
    gptsovits-api:
      type: command
      command: >-
        curl -s -G "http://<host>:9880/tts"
        --data-urlencode "text@{input_path}"
        --data-urlencode "text_lang=zh"
        --data-urlencode "prompt_lang=zh"
        --output "{output_path}"
      output_format: wav
      timeout: 60
      voice_compatible: true
```

Key: `--data-urlencode "text@{input_path}"` reads the text from file and URL-encodes it, avoiding shell injection.

### Mode B: Gradio WebUI (no standalone API)

If the Gradio WebUI is running (port 9874 by default) and `api.py` is not:

- **Best path**: start `api.py` alongside the WebUI
- **Alternative**: the TTS inference sub-WebUI (port 9872, start via "开启TTS推理WebUI" button) exposes a `get_tts_wav` Gradio API — see `references/gptsovits-tts-setup.md` Option C and template `templates/hermes_tts_gradio.py`
- **Not recommended**: parsing Gradio's internal `/api/predict/` endpoints for the main WebUI — fragile and version-dependent

## Config Reference: Custom Command Providers

### Supported placeholders

| Placeholder | Description | Example |
|---|---|---|
| `{input_path}` | Path to temp file containing input text | `/tmp/hermes_tts_abc/input.txt` |
| `{text_path}` | Alias for `{input_path}` | same |
| `{output_path}` | Expected path for output audio file | `/home/user/.hermes/cache/audio/clip.mp3` |
| `{format}` | Output audio format | `wav`, `mp3`, `ogg`, `flac` |
| `{voice}` | Voice name from config | `af_sky` |
| `{model}` | Model name from config | `tiny` |
| `{speed}` | Speed multiplier | `1.0` |

Use `{{` / `}}` for literal braces in the command template.

### Supported output formats

`mp3`, `wav`, `ogg`, `flac` — set `output_format` in the provider config.

### Common pitfalls

1. **Timeouts**: Set `timeout` high enough for the model. GPT-SoVITS can take 10-30s per sentence. Default is 120s.
2. **WSL-to-Windows networking**: Use `172.x.x.x` IP, not `localhost`, when the TTS engine runs on Windows and Hermes runs in WSL.
3. **Voice compatibility**: Set `voice_compatible: true` only when the output audio is already in OGG Opus format (Telegram voice bubbles). WAV/MP3 outputs set this false by default.
4. **Long text truncation**: Default cap is 5000 characters. Override with `max_text_length: 10000` per provider.
5. **Model already loaded in VRAM**: GPT-SoVITS loads models lazily. First request may take 30-60s. Subsequent requests are fast.

## Other Local TTS Engines

The same pattern works for any CLI-based TTS:

```yaml
# Kokoro (lightweight)
tts:
  provider: kokoro
  providers:
    kokoro:
      type: command
      command: "kokoro --text \"$(cat {input_path})\" --voice af_sky --speed 1.0 --output {output_path}"
      output_format: wav
      timeout: 30

# Coqui TTS (via CLI)
tts:
  provider: coqui
  providers:
    coqui:
      type: command
      command: "tts --text \"$(cat {input_path})\" --model_name tts_models/en/ljspeech/tacotron2-DDC --out_path {output_path}"
      output_format: wav
      timeout: 60

# Piper TTS (built-in provider, just for reference)
# Use the native "piper" provider instead — this is for custom configurations
```

## Verification

After configuring, test from any Hermes session:

```bash
# In Hermes CLI:
/voice tts
# Then say: "你好，这是一个测试"
```

Or test the command directly:

```bash
echo "你好世界" > /tmp/test_tts.txt
# Run your configured command (substitute placeholders manually):
curl -s -G "http://localhost:9880/tts" \
  --data-urlencode "text@/tmp/test_tts.txt" \
  --data-urlencode "text_lang=zh" \
  --output /tmp/test_tts.wav
# Check the file:
file /tmp/test_tts.wav
```

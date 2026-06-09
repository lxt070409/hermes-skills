# GPT-SoVITS v2 API Debugging Session — Scarborough Fair TTS

## Context
User wanted TTS evaluation of a Bilibili piano cover ("520限定斯卡布罗集市 钢琴翻弹"). Preferred 爱莉希雅 (Elysia) voice via GPT-SoVITS. The v2 API kept failing with `[Errno 22] Invalid argument` on model weight loading and TTS calls.

## Environment
- **OS**: Windows 11 + WSL2 (Ubuntu)
- **GPT-SoVITS**: v2pro at `D:\GPT-SoVITS-v2pro` (mounted at `/mnt/d/`)
- **API server**: `api_v2.py` running via Windows Python (`runtime/python.exe`) on port 9880
- **Hermes provider**: `hermes_tts_v2api.py` (Python urllib calling Windows API)

## Root Cause
**Model version mismatch**: The user's folder contained both 爱莉希雅 (v4) weights and 流萤 (v2ProPlus) weights. The inference_cli auto-detected the v2ProPlus SoVITS weight first and loaded it with the 爱莉希雅 GPT weight. This mixed-version state corrupted the v2 API, causing all subsequent `/tts` calls to fail with `[Errno 22] Invalid argument`.

## Debugging Timeline

### Phase 1 — Initial failure
- `hermes_tts_v2api.py` → server starts → `_load_character_weights()` fails:
  - GPT weights: ✅ `{"message":"success"}`
  - SoVITS weights: ❌ `400: "change sovits weight failed", "[Errno 22] Invalid argument"`
- All `/tts` calls (both GET and POST, JSON and URL params) returned the same error

### Phase 2 — Path exploration
- Tried absolute paths (`D:\...`), relative paths (`爱莉希雅\...`), URL-encoded vs raw
- All failed identically → the error wasn't path format, it was model loading

### Phase 3 — inference_cli approach (workaround)
- Used `GPT_SoVITS/inference_cli.py` directly with Windows Python
- Soundfile (`sf.write`) failed on Windows → wrote `inference_cli_scipy.py` using `scipy.io.wavfile.write` instead
- **But**: inference_cli auto-loaded the 流萤 v2ProPlus SoVITS model instead of the specified 爱莉希雅 — proving the version conflict

### Phase 4 — API state corruption
- Set 流萤 weights via `/set_sovits_weights` → success
- But all subsequent TTS calls still failed with `[Errno 22]`
- Even setting back to 爱莉希雅 GPT didn't fix it → the SoVITS model in memory was still the wrong version
- **Lesson**: Once the API enters a bad model state, it needs a full restart

### Phase 5 — User intervention + resolution
- User deleted the conflicting 流萤 weights from the project
- Restarted the API (fresh process, clean port)
- Both weight sets loaded ✅✅
- TTS returned 675KB wav ✅

## Key Files Referenced

| File | Purpose |
|------|---------|
| `api_v2.py` | FastAPI server, routes for /tts, /set_gpt_weights, /set_sovits_weights |
| `hermes_tts_v2api.py` | Starts API server + loads 爱莉希雅 weights |
| `hermes_tts.py` | Alternative inference_cli-based provider |
| `hermes_tts_play.py` | inference_cli + auto-play wrapper |
| `GPT_SoVITS/inference_cli.py` | Direct inference CLI (uses soundfile, fragile on Windows) |
| `GPT_SoVITS/inference_cli_scipy.py` | Fixed version using scipy.io.wavfile (written during session) |
| `GPT_SoVITS/configs/tts_infer_elysia.yaml` | API config with base model paths |
| `GPT_SoVITS/TTS_infer_pack/TTS.py` | Core inference pipeline, `init_vits_weights()` at line 493 |

## Quick Commands

```bash
# Kill old API process on Windows
powershell.exe -Command "Get-NetTCPConnection -LocalPort 9880 | Select-Object OwningProcess"
powershell.exe -Command "Stop-Process -Id <PID> -Force"

# Start fresh API
cd /mnt/d/GPT-SoVITS-v2pro
./runtime/python.exe -I api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer_elysia.yaml

# Load weights via API
# (See gptsovits-tts SKILL.md for the POST JSON example)

# Or use the Scipy-based CLI directly
./runtime/python.exe GPT_SoVITS/inference_cli_scipy.py \
  --gpt_model "GPT_weights_v4/爱莉希雅-e10.ckpt" \
  --sovits_model "SoVITS_weights_v4/爱莉希雅_e10_s270_l32.pth" \
  --ref_audio "爱莉希雅/reference_audios/中文/emotions/【默认】由此点亮名为未来的奇迹。.wav" \
  --ref_text "C:\\tmp\\ref_text.txt" \
  --ref_language "中文" \
  --target_text "C:\\tmp\\target_text.txt" \
  --target_language "中文" \
  --output_path "C:\\Users\\Public"
```

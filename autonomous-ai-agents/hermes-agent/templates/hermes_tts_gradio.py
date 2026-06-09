"""
Hermes TTS Provider — GPT-SoVITS Gradio TTS Sub-WebUI direct API call.

Calls the TTS inference sub-WebUI's `get_tts_wav` Gradio API directly.
No api.py needed — works with the Gradio WebUI's built-in TTS function.

Prerequisites:
- GPT-SoVITS Gradio WebUI running (port 9874 by default)
- "开启TTS推理WebUI" button clicked so the sub-WebUI is running on port 9872
- Reference audio file exists at the configured path

Usage (as Hermes command provider):
    python3 hermes_tts_gradio.py --input <text_file> --output <audio_file>
"""
import argparse
import json
import os
import struct
import sys
import urllib.request

# ======================== CONFIGURE THESE ========================

TTS_API_URL = "http://172.26.32.1:9872"  # TTS sub-WebUI address

# Reference audio (must exist on the Windows machine)
REF_AUDIO_PATH = r"D:\GPT-SoVITS\ref_audio\voice.wav"
REF_TEXT = "Reference audio transcript here"
REF_LANG = "中文"

# TTS parameters
TARGET_LANG = "中文"
TOP_K = 15
TOP_P = 1.0
TEMPERATURE = 1.0
SPEED = 1.0

# ================================================================


def _find_fn_index(config: dict, api_name: str) -> int:
    deps = config.get("dependencies", [])
    for i, dep in enumerate(deps):
        if dep.get("api_name") == api_name:
            return i
    raise ValueError(f"api_name={api_name} not found in Gradio config")


def _call_gradio_api(text: str, output_path: str) -> None:
    # 1. Get fn_index from Gradio config
    with urllib.request.urlopen(f"{TTS_API_URL}/config", timeout=10) as r:
        config = json.loads(r.read())
    fn_index = _find_fn_index(config, "get_tts_wav")

    # 2. Build input payload (17 parameters, order matters)
    input_data = [
        {"path": REF_AUDIO_PATH},  # 参考音频
        REF_TEXT,                   # 参考文本
        REF_LANG,                   # 参考语种
        text,                       # 合成文本
        TARGET_LANG,                # 目标语种
        "凑四句一切",               # 切分方式
        TOP_K, TOP_P, TEMPERATURE,  # top_k, top_p, temperature
        False,                      # 无参考文本模式
        SPEED,                      # 语速
        False,                      # 直接调整模式
        None,                       # 额外参考音频
        "8",                        # 采样步数
        False,                      # 超分(v3)
        0.3,                        # 句间停顿
        True,                       # CUDA加速
    ]

    payload = {
        "data": input_data,
        "fn_index": fn_index,
        "session_hash": "hermes_tts",
    }

    req = urllib.request.Request(
        f"{TTS_API_URL}/api/predict/",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read())

    # 3. Parse result — Gradio returns a server file path
    data = result.get("data", [])
    if not data or data[0] is None:
        raise RuntimeError(f"TTS failed: {result.get('error', 'unknown')}")

    audio_file = data[0]
    download_url = f"{TTS_API_URL}/file={audio_file}"

    with urllib.request.urlopen(download_url, timeout=60) as r:
        with open(output_path, "wb") as f:
            f.write(r.read())


def _write_silent_wav(path: str, duration_sec: float = 0.5) -> None:
    sample_rate = 24000
    num_samples = int(sample_rate * duration_sec)
    with open(path, "wb") as f:
        f.write(b"RIFF")
        f.write(struct.pack("<I", 36 + num_samples * 2))
        f.write(b"WAVE")
        f.write(b"fmt ")
        f.write(struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16))
        f.write(b"data")
        f.write(struct.pack("<I", num_samples * 2))
        f.write(b"\x00\x00" * num_samples)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", "-i", required=True)
    parser.add_argument("--output", "-o", required=True)
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            text = f.read().strip()
    except UnicodeDecodeError:
        with open(args.input, "r", encoding="gbk") as f:
            text = f.read().strip()

    if not text:
        _write_silent_wav(args.output)
        return

    _call_gradio_api(text, args.output)


if __name__ == "__main__":
    main()

# GPT-SoVITS Character Inventory

All characters available at `D:\\GPT-SoVITS-v2pro\\` (mounted at `/mnt/d/GPT-SoVITS-v2pro/`).

## Cross-Lingual Capability

All character models support cross-lingual TTS via `text_lang` parameter.
See SKILL.md → "Cross-Lingual TTS (text_lang)" section for details and examples.

## Quick Switch Cheatsheet

Replace `GATEWAY_IP` with the WSL gateway IP (typically `172.26.32.1`).

```bash
# Switch to character X
curl -s "http://GATEWAY_IP:9880/set_gpt_weights?weights_path=GPT_weights_v4%5C%E7%88%B1%E8%8E%89%E5%B8%8C%E9%9B%85-e10.ckpt"
curl -s "http://GATEWAY_IP:9880/set_sovits_weights?weights_path=SoVITS_weights_v4%5C%E7%88%B1%E8%8E%89%E5%B8%8C%E9%9B%85_e10_s270_l32.pth"
```

---

## 爱莉希雅 (Elysia) 🎀

| Attribute | Value |
|-----------|-------|
| **GPT weights** | `GPT_weights_v4\爱莉希雅-e10.ckpt` (149 MB) |
| **SoVITS weights** | `SoVITS_weights_v4\爱莉希雅_e10_s270_l32.pth` (73 MB) |
| **Model version** | v4 |
| **⭐ 默认 Ref audio** | `爱莉希雅\reference_audios\中文\emotions\【普通】嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。.wav` |
| **⭐ 默认 Prompt text** | `嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。` |
| **Prompt lang** | `zh` |
| **备选 Ref audio** | 见下方情感变体表格 |
| **Also at** | `爱莉希雅\爱莉希雅-e10.ckpt` + `爱莉希雅\爱莉希雅_e10_s270_l32.pth` (duplicate in char folder) |
| **参数状态** | 正在调优中（探索过 temp=0.4~1.2 范围），尚未最终确认 |

### 爱莉希雅 参考音频变体

用户通过对比后选定【普通】为默认（自然日常感），备选如下：

| 情感 | Ref audio 路径 | Prompt text |
|------|---------------|-------------|
| 🎵 **普通（默认）** | `爱莉希雅\reference_audios\中文\emotions\【普通】嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。.wav` | `嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。` |
| 😊 开心 | `爱莉希雅\reference_audios\中文\emotions\【开心】放心了，我会好好加油的，说到做到，等你准备好了就出发吧。.wav` | `放心了，我会好好加油的，说到做到，等你准备好了就出发吧。` |
| 😢 感动 | `爱莉希雅\reference_audios\中文\emotions\【感动】悲剧并非终结，而是希望的起始。.wav` | `悲剧并非终结，而是希望的起始。` |
| 😌 默认（旧） | `爱莉希雅\reference_audios\中文\emotions\【默认】由此点亮名为未来的奇迹。.wav` | `由此点亮名为未来的奇迹。` |

---

## 薇薇安 (Vivian) 👗

| Attribute | Value |
|-----------|-------|
| **GPT weights** | `GPT_weights_v2ProPlus\薇薇安-e10.ckpt` (149 MB) |
| **SoVITS weights** | `SoVITS_weights_v2ProPlus\薇薇安_e10_s1040_l32.pth` (73 MB) |
| **Model version** | v2ProPlus (cross-compatible with v4 GPT base) |
| **Ref audio** | `薇薇安\reference_audios\中文\emotions\【默认】我憎恶自己的眼泪，我憎恶自己的存在。.wav` |
| **Prompt text** | `我憎恶自己的眼泪，我憎恶自己的存在。` |
| **Prompt lang** | `zh` |
| **Also at** | `薇薇安\薇薇安-e10.ckpt` + `薇薇安\薇薇安_e10_s1040_l32.pth` (duplicate in char folder) |
| **Default params** | `temperature=0.7, sample_steps=48, top_p=0.8, top_k=10, speed_factor=1.0` (用户确认：减少换气声) |

---

## 昔涟 (Xilian) 🌙

**默认参考音频：**【开心】那时我们都是小孩子呢。— 用户试听了全部四种情感（吃惊/开心/生气/恐惧/难过）后选定此作为日常对话参考。

| Attribute | Value |
|-----------|-------|
| **GPT weights** | `GPT_weights_v2ProPlus\昔涟-e10.ckpt` (149 MB) |
| **SoVITS weights** | `SoVITS_weights_v2ProPlus\昔涟_e10_s330.pth` |
| **Model version** | v2ProPlus |
| **⭐ 默认 Ref audio** | `昔涟\reference_audios\中文\emotions\【开心】那时我们都是小孩子呢。.wav` |
| **⭐ 默认 Prompt text** | `那时我们都是小孩子呢。` |
| **备选 Ref audio** | 见下方情感变体表格 |
| **Default params** | `temperature=1.1, sample_steps=48, top_p=0.95, top_k=20, speed_factor=1.05`（用户确认：搭配【开心】参考音频，情感自然） |
| **Also at** | `昔涟\昔涟-e10.ckpt` + `昔涟\昔涟_e10_s330.pth` (duplicate in char folder) |

### 昔涟 情感参考音频变体

用户可通过指定不同 ref audio 来改变输出语气：

| 情感 | Ref audio 路径 | Prompt text |
|------|---------------|-------------|
| 😊 **开心（默认）** | `昔涟\reference_audios\中文\emotions\【开心】那时我们都是小孩子呢。.wav` | `那时我们都是小孩子呢。` |
| 😲 吃惊 | `昔涟\reference_audios\中文\emotions\【吃惊】这片麦田可是我们的宝贝，不能随便踩进去哦。会把希望踩坏的。.wav` | `这片麦田可是我们的宝贝，不能随便踩进去哦。会把希望踩坏的。` |
| 😠 生气 | `昔涟\reference_audios\中文\emotions\【生气】嗯，毕竟…你可是我们的憧憬呀。.wav` | `嗯，毕竟…你可是我们的憧憬呀。` |
| 😨 恐惧 | `昔涟\reference_audios\中文\emotions\【恐惧】就像你的名字那样，背负起最初的混沌，和这个我们深爱的世界吧…….wav` | `就像你的名字那样，背负起最初的混沌，和这个我们深爱的世界吧……` |
| 😢 难过 | `昔涟\reference_audios\中文\emotions\【难过】是呀。看着眼前的世界，悲伤的念头还是化作了现实…….wav` | `是呀。看着眼前的世界，悲伤的念头还是化作了现实……` |
| 😶 其他（呼吸） | `昔涟\reference_audios\中文\emotions\【其他】（均匀的呼吸声）.wav` | （仅呼吸声，不适合做 prompt） |

---

## 耀嘉音 🎤

| Attribute | Value |
|-----------|-------|
| **GPT weights** | `GPT_weights_v2ProPlus\耀嘉音-e10.ckpt` (149 MB) |
| **SoVITS weights** | `SoVITS_weights_v2ProPlus\耀嘉音_e10_s490_l32.pth` |
| **Model version** | v2ProPlus |
| **Also at** | `耀嘉音\耀嘉音-e10.ckpt` + `耀嘉音\耀嘉音_e10_s490_l32.pth` (duplicate in char folder) |
| **Note** | Reference audio path not yet discovered — needs listing |

---

## 流萤 🔥

| Attribute | Value |
|-----------|-------|
| **GPT weights** | `流萤\流萤-e10.ckpt` (149 MB) |
| **SoVITS weights** | `流萤\流萤_e10_s250.pth` |
| **Model version** | Unknown (only in char folder, not in v2ProPlus dir) |
| **Note** | Only in dedicated folder, no v2ProPlus symlink — weights may be from a different base model version |

---

## Directory Structure

```
GPT-SoVITS-v2pro/
├── GPT_weights_v4/
│   └── 爱莉希雅-e10.ckpt
├── SoVITS_weights_v4/
│   └── 爱莉希雅_e10_s270_l32.pth
├── GPT_weights_v2ProPlus/
│   ├── 爱莉希雅-e10.ckpt
│   ├── 薇薇安-e10.ckpt
│   ├── 昔涟-e10.ckpt
│   └── 耀嘉音-e10.ckpt
├── SoVITS_weights_v2ProPlus/
│   ├── 爱莉希雅_e10_s270_l32.pth
│   ├── 薇薇安_e10_s1040_l32.pth
│   ├── 昔涟_e10_s330.pth
│   └── 耀嘉音_e10_s490_l32.pth
├── 爱莉希雅/          # duplicate: both weights + reference audios
├── 薇薇安/            # duplicate: both weights + reference audios
├── 昔涟/              # duplicate: both weights + reference audios (6 emotion variants)
├── 耀嘉音/            # duplicate: both weights (no reference audios found)
└── 流萤/              # only here: both weights (no reference audios found)
```

## Usage Notes

- **Default startup**: API loads 爱莉希雅 v4 weights from `tts_infer_elysia.yaml` (custom section).
- **Switching is fast** (<2 seconds) — only character weights are swapped, base model stays hot in GPU.
- **V4 vs v2ProPlus**: GPT weights cross-compatible (same `s1v3.ckpt` base). SoVITS weights are complete checkpoints — swapping between versions usually works.
- **To discover a character's reference audio**: `find /mnt/d/GPT-SoVITS-v2pro/<char_name>/ -name "*.wav" 2>/dev/null | head -5`
- **Emotion reference audios**: Changing ref_audio can dramatically change the emotional tone of the output — the model learns speaking style (pitch, tempo, breathiness) from the reference.

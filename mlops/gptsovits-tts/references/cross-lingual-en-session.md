# Cross-Lingual English TTS — Verified Parameters (May 2026)

Tested with 爱莉希雅 (Elysia) voice, Chinese reference audio, English text.
API endpoint: `http://172.26.32.1:9880/tts` (POST, JSON body).

## Verified Parameter Combos

### English text, clean / no breathing

For formal presentation speech — minimal artifacts, clear enunciation.

```json
{
  "text": "In short, Hermes is an open-source AI agent framework...",
  "text_lang": "en",
  "ref_audio_path": "D:\\GPT-SoVITS-v2pro\\爱莉希雅\\reference_audios\\中文\\emotions\\【普通】嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。.wav",
  "prompt_text": "嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。",
  "prompt_lang": "zh",
  "media_type": "wav",
  "top_k": 10,
  "temperature": 0.7,
  "top_p": 0.8,
  "sample_steps": 48,
  "speed_factor": 1.0,
  "repetition_penalty": 1.35,
  "batch_size": 1,
  "parallel_infer": true,
  "streaming_mode": false
}
```

**Result**: 873 KB / ~20s speech. Clean output, very little breathing. Slight Chinese accent but clearly intelligible.

### Short English sentence, standard quality

For quick tests or casual utterances.

```json
{
  "text": "Good morning everyone. Today I am going to talk about Hermes, an AI agent that lives in your terminal.",
  "text_lang": "en",
  "ref_audio_path": "D:\\GPT-SoVITS-v2pro\\爱莉希雅\\reference_audios\\中文\\emotions\\【普通】嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。.wav",
  "prompt_text": "嗨想我了吗？不论何时何地，爱莉希雅都会回应你的期待。",
  "prompt_lang": "zh",
  "media_type": "wav",
  "top_k": 15,
  "temperature": 1.0,
  "sample_steps": 32,
  "batch_size": 1,
  "parallel_infer": true,
  "streaming_mode": false
}
```

**Result**: 701 KB / ~16s speech. Slightly more breathing than clean params, but natural intonation.

## Output File Sizes (Reference)

| Content | Approx duration | File size |
|---------|----------------|-----------|
| ~15 words (short sentence) | ~8s | ~400 KB |
| ~30 words (medium sentence) | ~16s | ~700 KB |
| ~40+ words (long sentence) | ~20s+ | ~870 KB |

## Notes

- All characters using Chinese ref audio (`prompt_lang: zh`) can produce English speech by setting `text_lang: en`
- Voice timbre is preserved; accent is Chinese-flavored
- API timeout of 180s is safe for up to ~60s of generated audio
- Always save to Windows desktop AND send via MEDIA for this user

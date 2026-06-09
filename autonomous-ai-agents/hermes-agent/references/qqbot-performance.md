# QQ Bot Gateway Performance Reference

> Detailed analysis of the QQ Bot adapter's message pipeline, streaming limitations, and optimization recipes. Companion to the "Gateway Performance Tuning" section in SKILL.md.

## Message Pipeline (adapter.py)

```
Agent generates full response
  → send() (line 2305)
    → format_message() — trim/format
    → truncate_message() — split at MAX_MESSAGE_LENGTH (4000)
    → _send_chunk() per chunk — retry 3× with exponential backoff
      → _send_c2c_text() / _send_group_text() / _send_guild_text()
        → REST API POST to api.sgroup.qq.com
```

**Key property:** `SUPPORTS_MESSAGE_EDITING = False` — QQ Bot API does not support editing sent messages.

## Streaming: Not Supported for Gateway

`display.streaming: true` (config key) only applies to the CLI (`cli.py`). Gateway adapters do not call the LLM in streaming mode; they collect the full response and pass it to `send()`.

The QQ adapter's `send()` is at line 2305-2336 of `gateway/platforms/qqbot/adapter.py`. It:
1. Waits for full response string
2. Chunks at 4000 chars
3. Sends each chunk sequentially with reply_to on first chunk only

## Typing Indicator: Constants Defined, Not Implemented

The QQ adapter defines:
```python
_TYPING_INPUT_SECONDS = 60      # duration QQ shows "typing..." (line ~161)
_TYPING_DEBOUNCE_SECONDS = 50   # refresh interval (line ~162)
```

QQ Bot API supports `MSG_TYPE_INPUT_NOTIFY = 6` for typing indicators, but `send_typing()` is **not implemented** in the adapter. Only the constants exist (declared but never referenced after `__init__`).

To add: a `send_typing()` method that POSTs to the guild/C2C/group channel with `msg_type: 6` (input notify), debounced per chat_id.

## Speed Optimization Recipe (Tested on DeepSeek V4 Flash)

### Before optimisation baseline

| Metric | Value |
|--------|-------|
| Model | deepseek-v4-flash |
| Personality | kawaii (150+ chars) |
| max_turns | 90 |
| Enabled toolsets | 23 |
| Compression threshold | 50% |
| Compression target | 20% |

### After optimisation

| Metric | Value |
|--------|-------|
| Personality | concise (~50 chars) |
| max_turns | 30 |
| Enabled toolsets | 14 (core only) |
| Compression threshold | 40% |
| Compression target | 15% |

### Commands executed

```bash
# Config changes
hermes config set agent.max_turns 30
hermes config set display.personality concise
hermes config set compression.threshold 0.40
hermes config set compression.target_ratio 0.15

# Toolset disable for QQ
hermes tools disable browser
hermes tools disable computer_use
hermes tools disable image_gen
hermes tools disable video
hermes tools disable video_gen
hermes tools disable spotify
hermes tools disable homeassistant
hermes tools disable yuanbao
hermes tools disable moa
```

### Verification

```bash
hermes config           # confirm settings
hermes tools list       # confirm only essential tools enabled
# /reset on QQ to pick up changes
```

## Adapter Source Map

| File | Key content |
|------|-------------|
| `gateway/platforms/qqbot/adapter.py` | Main adapter (~3071 lines) — connect, send, receive, STT |
| `gateway/platforms/qqbot/constants.py` | API endpoints, timeouts, message type constants |
| `gateway/platforms/qqbot/utils.py` | Helpers (coerce list, user-agent) |
| `gateway/platforms/qqbot/keyboards.py` | Inline keyboard (approval buttons) |
| `gateway/platforms/qqbot/chunked_upload.py` | Large file upload via chunks |
| `gateway/platforms/qqbot/crypto.py` | Crypto utilities |
| `gateway/platforms/qqbot/onboard.py` | QR-code login flow |

## Known Gaps

1. `send_typing()` not implemented — typing indicator constants exist but are dead code
2. No streaming support — all gateway responses are buffered
3. No true message editing — QQ Bot API does not support it

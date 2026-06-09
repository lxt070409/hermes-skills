# QQ Bot — 响应速度优化 & 打字指示器

## 响应速度调优

适用于 Hermes QQ Bot 的六大加速手段（按效果排序）：

### 1. 关掉无关的工具集
QQ 场景下不需要的工具集会膨胀 system prompt，每次推理都多花 tokens。

```bash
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

修改后需 `/reset` 新会话生效。预期减少 30~50% 响应时间。

### 2. 降低 max_turns
Agent 默认最多 90 轮工具调用，QQ 场景下过高。

```bash
hermes config set agent.max_turns 30
```

### 3. 切换简洁 personality
`kawaii` 等带颜文字/语气词的人格增加 ~150 tokens 的 system prompt。
换用 `concise` 可节省约 100 tokens。

```bash
hermes config set display.personality concise
```
或在 QQ 上发 `/personality concise`

### 4. 激进压缩
```bash
hermes config set compression.threshold 0.40   # 50%→40%
hermes config set compression.target_ratio 0.15 # 20%→15%
```

### 5. 选对模型
DeepSeek Flash 系列已是延迟最低的选择。避免用 Claude Sonnet / GPT-4 等重模型。

### 6. 配置 Web 搜索 API Key
`web` 工具无 API Key 时会空转失败再回退，反而更慢。
建议配 Tavily 或 Exa 的免费额度：`.env` 中添加 `TAVILY_API_KEY=xxx`。

---

## 打字指示器（"对方正在输入…"）

### 架构概览

```
QQ API (input_notify, msg_type=6)
    ↑
QQAdapter.send_typing()      ← 在 adapter.py 第 2931 行
    ↑
gateway/run.py               ← 在 _handle_message_with_agent() 中
   ├─ 第 7705 行: send_typing()  — Agent 开始前触发
   └─ 第 7726 行: stop_typing()  — Agent 完成后清除
```

### 已实现的能力

- **文件**: `gateway/platforms/qqbot/adapter.py` — `send_typing()` 方法
- **持续时间**: 60 秒（由 `_TYPING_INPUT_SECONDS` 控制）
- **防抖**: 50 秒内不会重复发送（`_TYPING_DEBOUNCE_SECONDS`）
- **触发时机**: Agent 开始处理消息时调用（`run.py` 第 7705 行，当前会话新增）
- **停止时机**: Agent 完成后自动清理（`run.py` 第 7726 行，已有逻辑）

### 限制

| 限制 | 原因 |
|------|------|
| ❌ 仅支持 C2C（私聊） | QQ Bot API 不提供群聊的 input_notify |
| ❌ 群聊无打字指示 | QQ API 限制，无法绕过 |
| ❌ 仅单次触发，非持续轮询 | 60 秒一次对大多数 Agent 任务足够，无需 `_keep_typing` 循环 |

### 实现细节

`send_typing()` 使用 QQ Bot REST API 的 `v2/users/{openid}/messages` 端点，发送 `msg_type: 6` (INPUT_NOTIFY)：

```python
body = {
    "msg_type": MSG_TYPE_INPUT_NOTIFY,          # 6
    "msg_id": msg_id,                           # 原始消息ID
    "input_notify": {
        "input_type": 1,                        # 1=typing
        "input_second": self._TYPING_INPUT_SECONDS,  # 60
    },
    "msg_seq": msg_seq,
}
```

需要 `_last_msg_id[chat_id]` 有值——该值在 `_on_message()` 处理每一条入站消息时填充。

---

## 流式输出（不适用）

QQ 适配器不支持流式输出。原因：

- `QQAdapter.SUPPORTS_MESSAGE_EDITING = False` — QQ Bot API 不支持编辑已发送消息
- `gateway/run.py` 在 `_handle_message_with_agent()` 中检测到 `SUPPORTS_MESSAGE_EDITING=False` 时会显式跳过流式：
  ```python
  if not _adapter_supports_edit:
      raise RuntimeError("skip streaming for non-editable platform")
  ```
- `display.streaming` 配置**只对 CLI 终端生效**，不适用于任何消息平台网关

替代方案：打字指示器（见上） + 分块发送（超 4000 字符自动切段）。

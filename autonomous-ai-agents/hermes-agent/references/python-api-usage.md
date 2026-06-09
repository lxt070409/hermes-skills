# Using AIAgent as a Python Library — Reference

This reference documents the technique for importing Hermes's core `AIAgent` class directly as a Python library, bypassing the CLI entirely. This enables custom frontends, API wrappers, automation scripts, and web UIs.

## Architecture Pattern

```
Browser (HTML/JS)  ──SSE──►  Python Server (FastAPI)
                                       │
                              asyncio.Queue ◄── run_in_executor
                                       │
                              AIAgent.chat()  ──► LLM API
                                       │
                              stream_delta_callback()
```

The key insight: `AIAgent.chat()` is **synchronous** but supports a `stream_callback` parameter. To bridge it with async web frameworks:

1. Create an `asyncio.Queue`
2. Run `agent.chat()` in a thread pool executor
3. The `stream_callback` pushes tokens into the queue via `run_coroutine_threadsafe`
4. An async generator reads from the queue and yields SSE events

## Complete Server (FastAPI + SSE)

```python
#!/usr/bin/env python3
import sys, os, json, asyncio, uuid
from pathlib import Path
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sse_starlette.sse import EventSourceResponse
import uvicorn, yaml

# ── Hermes imports ──────────────────────────
HERMES_HOME = Path.home() / ".hermes" / "hermes-agent"
sys.path.insert(0, str(HERMES_HOME))
from run_agent import AIAgent
from hermes_constants import get_hermes_home
from hermes_state import SessionDB

# ── Config ──────────────────────────────────
# IMPORTANT: config.yaml has `api_key: ollama` as a placeholder.
# The real credential lives in ~/.hermes/.env as DEEPSEEK_API_KEY.
# Always load .env via dotenv before reading config.yaml!
from dotenv import load_dotenv
load_dotenv(get_hermes_home() / ".env")

with open(get_hermes_home() / "config.yaml") as f:
    cfg = yaml.safe_load(f) or {}
mc = cfg.get("model", {})

# Map provider name to its env var for the actual credential
_ENV_KEY_MAP = {
    "deepseek": "DEEPSEEK_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
}
provider_name = mc.get("provider", "deepseek")
api_key = os.environ.get(
    _ENV_KEY_MAP.get(provider_name, ""),
    mc.get("api_key", ""),
)
base_url = os.environ.get(
    f"{provider_name.upper()}_BASE_URL",
    mc.get("base_url", ""),
)

session_db = SessionDB(get_hermes_home() / "state.db")

class AgentManager:
    '''Reuse agents per session_id across turns.'''
    def __init__(self):
        self._agents = {}
        self._locks = {}

    def get_or_create(self, sid: str) -> AIAgent:
        if sid not in self._agents:
            self._agents[sid] = AIAgent(
                model=mc.get("default", "deepseek-v4-flash"),
                provider=provider_name,
                api_key=api_key,
                base_url=base_url,
                enabled_toolsets=cfg.get("toolsets", ["terminal", "file", "web"]),
                max_iterations=30, quiet_mode=True,
                platform="web", session_id=sid, session_db=session_db,
            )
        return self._agents[sid]

manager = AgentManager()
app = FastAPI()

# ── SSE Chat Endpoint ──────────────────────
@app.post("/api/chat")
async def chat(message: str = Query(...), session_id: str = Query(default=None)):
    sid = session_id or f"web_{uuid.uuid4().hex[:12]}"
    queue = asyncio.Queue()

    async def runner():
        loop = asyncio.get_event_loop()
        def on_token(tok: str):
            asyncio.run_coroutine_threadsafe(
                queue.put({"event": "token", "data": tok}), loop)
        agent = manager.get_or_create(sid)
        async with manager._locks.setdefault(sid, asyncio.Lock()):
            await loop.run_in_executor(None, agent.chat, message, on_token)
        await queue.put({"event": "done", "session_id": sid})

    asyncio.create_task(runner())

    async def gen():
        while True:
            ev = await queue.get()
            if ev["event"] == "done":
                yield {"event": "session_id", "data": ev.get("session_id", sid)}
                break
            yield ev

    return EventSourceResponse(gen())

# ── Session Listing ─────────────────────────
@app.get("/api/sessions")
async def list_sessions(limit: int = 50):
    result = []
    for s in session_db.list_sessions_rich()[:limit]:
        title = s.get("title")
        if not title:
            msgs = session_db.get_messages(s["id"])
            for m in msgs:
                if m.get("role") == "user" and m.get("content"):
                    title = m["content"][:60]
                    break
        result.append({
            "id": s["id"], "title": title or f"对话 {s['id'][-8:]}",
            "started_at": s.get("started_at"), "message_count": s.get("message_count"),
        })
    return result

@app.get("/")
async def index():
    return FileResponse("static/index.html")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=3000)
```

## Frontend (Simplified)

Minimal HTML/JS for consuming the SSE stream:

```javascript
const url = `/api/chat?message=${encodeURIComponent(text)}&session_id=${sid}`;
const es = new EventSource(url);

es.addEventListener('token', (e) => {
    // e.data contains a text token
    chatBubble.textContent += e.data;
});

es.addEventListener('session_id', (e) => {
    currentSessionId = e.data;  // server-assigned session ID
    es.close();
    loading = false;
});
```

For a full Kimi-style UI with session sidebar, markdown, and code highlighting, see the project at `~/.hermes/hermes-web/`.

## Key Facts

| Fact | Detail |
|------|--------|
| Venv Python | `~/.hermes/hermes-agent/venv/bin/python` |
| Agent class | `from run_agent import AIAgent` |
| Streaming callback | `stream_callback` param on `chat()`, called with each text delta |
| Session DB | `SessionDB(get_hermes_home() / "state.db")` |
| Config | `yaml.safe_load(open(get_hermes_home() / "config.yaml"))` |
| SSE lib | `sse_starlette.sse.EventSourceResponse` (pre-installed in venv) |
| Port | Default 3000, override via `HERMES_WEB_PORT` or `server.py` |
| AIAgent.__init__ params | `model`, `provider`, `api_key`, `base_url`, `session_id`, `session_db`, `enabled_toolsets`, `max_iterations`, `quiet_mode`, `stream_delta_callback`, and 40+ more (see `run_agent.py` at line ~385) |

## Pitfalls

1. **Always use the venv Python**. The system Python at `/usr/bin/python3` won't have `fastapi`, `uvicorn`, `sse_starlette`, `yaml`, or Hermes's own deps (`dotenv`, etc.).
2. **Threading model**. `agent.chat()` blocks the calling thread. For async web servers, always wrap it in `loop.run_in_executor(None, ...)`.
3. **Stream callback is synchronous**. It runs inside the agent's thread. Use `asyncio.run_coroutine_threadsafe()` to push into an async queue.
4. **Session persistence is automatic**. Once you pass `session_id` + `session_db` to `AIAgent`, every message is saved to `state.db`. No extra save calls needed.
5. **Config mirrors CLI**. If you change the model via `hermes model`, your web app picks it up on next restart (since it reads `config.yaml` at startup). For hot-reload, re-read config on each request.
6. **Agent lock per session**. Without a lock, sending two messages to the same `session_id` simultaneously causes interleaved conversation history corruption. Use `asyncio.Lock` per session.

# Adding a Gateway Slash Command — Concrete Recipe

Based on the `/gatewaystop` implementation. Use this as a template when
adding any new gateway-only slash command to Hermes Agent.

## Files Touched

```
hermes_cli/commands.py          — CommandDef registration
gateway/run.py                  — hot-path intercept + cold-path dispatch + handler
locales/en.yaml (+ zh, ja...)   — i18n strings
```

## Step-by-Step

### 1. Register in `hermes_cli/commands.py`

Add a `CommandDef` entry to the `COMMAND_REGISTRY` list. Gateway-only commands
set `gateway_only=True`:

```python
CommandDef("gatewaystop", "Gracefully stop the gateway (equivalent to Ctrl+C in terminal)", "Gateway",
           gateway_only=True),
```

### 2. Hot-path intercept in `gateway/run.py`

~line 6115, inside `_handle_message()`, after the `/restart` intercept:

```python
# /gatewaystop must drain running agents and gracefully stop the gateway.
if _cmd_def_inner and _cmd_def_inner.name == "gatewaystop":
    logger.info("GATEWAYSTOP via hot path — draining running agents then stopping")
    return await self._handle_gatewaystop_command(event)
```

### 3. Cold-path dispatch in `gateway/run.py`

~line 6547, inside `_dispatch_command()`, after the `/restart` branch:

```python
if canonical == "gatewaystop":
    return await self._handle_gatewaystop_command(event)
```

### 4. Handler method in `gateway/run.py`

Add after `_handle_restart_command` (~line 9002). Two shutdown patterns:

**Stop-only** (like `/gatewaystop` / SIGINT) — call `self.stop()` directly:

```python
async def _handle_gatewaystop_command(self, event: MessageEvent) -> Union[str, EphemeralReply]:
    """Handle /gatewaystop — gracefully stop the gateway,
    equivalent to pressing Ctrl+C in the terminal."""
    if not self._running or self._draining:
        return EphemeralReply("Gateway is already stopping...")

    active_agents = self._running_agent_count()
    logger.info(
        "GATEWAYSTOP via command — draining %d active agent(s) then stopping",
        active_agents,
    )
    asyncio.create_task(self.stop())
    if active_agents:
        return t("gateway.draining", count=active_agents)
    return EphemeralReply(t("gateway.stop.gateway_stopping"))
```

**Restart** (like `/restart`) — use `request_restart()` instead:

```python
active_agents = self._running_agent_count()
self.request_restart(detached=True, via_service=False)
if active_agents:
    return t("gateway.draining", count=active_agents)
return EphemeralReply(t("gateway.restart.restarting"))
```

### 5. i18n strings

In `locales/en.yaml`:

```yaml
  stop:
    gateway_stopping: "⚡ Gateway is stopping gracefully as requested..."
```

In `locales/zh.yaml`:

```yaml
  stop:
    gateway_stopping: "⚡ 网关正在优雅停止中..."
```

### 6. Verification

```bash
# Run syntax checks
python3 -c "import ast; ast.parse(open('hermes_cli/commands.py').read())"
python3 -c "import ast; ast.parse(open('gateway/run.py').read())"

# After restarting the gateway:
hermes gateway restart

# On any messaging platform:
#   /gatewaystop
```

## Pitfalls

- **Hot path is NOT optional for lifecycle commands.** Without it, `/gatewaystop`
  sent while an agent is busy gets queued as user text and silently discarded.
- **`stop()` vs `request_restart()`:** `request_restart()` calls
  `self.stop(restart=True)` — after draining sessions it spawns a new process.
  `self.stop()` with default `restart=False` just exits. Pick the right one.
- **Idempotency guard:** Check `self._running` and `self._draining` to avoid
  calling `stop()` multiple times.
- **Do NOT add to `ACTIVE_SESSION_BYPASS_COMMANDS`.** It's a documentation
  subset; `should_bypass_active_session()` already allows all resolvable
  slash commands through.

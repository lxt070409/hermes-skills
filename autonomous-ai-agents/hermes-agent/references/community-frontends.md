# Community-Built Hermes Frontends / GUIs

Community projects that provide graphical interfaces for Hermes Agent.
**None are official NousResearch releases** — community-maintained.

---

## 1. hermes-desktop (Native Desktop App)

| Attribute | Value |
|-----------|-------|
| Repo | https://github.com/fathah/hermes-desktop |
| Stars | ~8,800+ |
| Tech | TypeScript + Electron + Vite |
| License | MIT |
| Downloads | https://hermesagents.cc/ |
| Telegram | @hermes_agent_desktop |

**What it is:** A full native desktop GUI for Hermes Agent. Installs, configures, and lets you chat with Hermes in a windowed application instead of the terminal.

**Features:**
- Chat interface with message bubbles
- Profile management (GUI for create/switch/configure)
- Model & Provider picker (visual provider list, API key entry)
- Tools & Skills browser (enable/disable graphically)
- Schedule (cron) management
- Messaging gateway setup
- Session history & search
- Built-in install wizard (uses official Hermes install script)

**Platforms:** Windows (exe installer), macOS (DMG), Linux (AppImage / RPM).

**Pitfalls:**
- Windows installer is not code-signed — SmartScreen warns on first launch
- WSL users: installer may stall at "Switching to root user" needing passwordless sudo
- Fedora RPM is not GPG-signed — use `--nogpgcheck`

**Active development** — features change, some things may break.

---

## 2. hermes-webui (Web App)

| Attribute | Value |
|-----------|-------|
| Repo | https://github.com/nesquena/hermes-webui |
| Stars | ~9,600+ |
| Tech | Python + vanilla JS |
| License | MIT |

**What it is:** A lightweight, dark-themed web UI for Hermes Agent that runs in any browser (desktop + mobile). Full parity with the CLI experience — no build step, no bundler, no framework.

**Features:**
- Three-panel layout: sessions sidebar | chat | workspace file browser
- Profile & model switching in composer footer
- Circular context ring showing token usage
- Hermes Control Center launcher (all settings in one place)
- Light/dark mode
- Password-protected access

**Setup:** Pure Python + vanilla JS — no build step. Just run it and open in a browser.

---

## 3. What to Recommend

| Goal | Recommend |
|------|-----------|
| "I want a real desktop window app" | hermes-desktop (Electron) |
| "I want to use Hermes from my browser / phone" | hermes-webui |
| "I want the richest terminal experience" | `hermes --tui` (bundled React Ink TUI) |
| "I want it fully offline / no extra dependencies" | `hermes --tui` (already installed) |

---

## When Searching for Community Projects

When asked about Hermes ecosystem status (GUIs, desktop apps, etc.):
- **Do NOT limit the search to the local codebase** (`~/.hermes/hermes-agent/`) — community projects live in separate repos under different GitHub accounts.
- Use `api.github.com/search/repositories` with keywords like `hermes-agent gui desktop webui electron tauri` to find community projects.
- Hermes has NO official GUI — all graphical interfaces are community-built.

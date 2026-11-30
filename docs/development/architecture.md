# Architecture

A single Windows process hosts everything. The UI is a local web page shown in an Edge/Chrome "app" window.

```mermaid
flowchart LR
  subgraph PC["HomeClient.exe"]
    PW["Power watcher<br/>(hidden window:<br/>shutdown, sleep, wake)"]
    PR["Process watcher<br/>(app open/close)"]
    EN["Engine<br/>(match triggers,<br/>run steps)"]
    API["Local API + UI<br/>FastAPI on 127.0.0.1"]
    CFG[("config.json")]
    PW --> EN
    PR --> EN
    API <--> EN
    API <--> CFG
    EN --> CFG
  end
  UI["App window<br/>(Edge --app)"] <--> API
  subgraph EXT["Services you connect"]
    GA["Google Assistant API"]
    CAST["Cast speakers (LAN)"]
    HA["Home Assistant"]
    WH["Webhooks"]
  end
  EN --> EXT
```

## Modules

| Module | Responsibility |
|---|---|
| `ghclient/app.py` | Entry point: single instance, logging, sign-in detection, wiring, app window, tray |
| `ghclient/engine.py` | Event → matching automations → ordered steps; placeholders, cooldowns, pause |
| `ghclient/model.py` | Validation of automations and quick commands; backup export/import |
| `ghclient/config.py` | Thread-safe JSON store with atomic writes, migrations and daily snapshots |
| `ghclient/server.py` | REST API, SSE activity stream, security guard, static UI |
| `ghclient/watchers/power.py` | Hidden Win32 window: `WM_QUERYENDSESSION` (holds shutdown via `ShutdownBlockReasonCreate`), `WM_POWERBROADCAST` |
| `ghclient/watchers/processes.py` | Polls the process list (psutil) and emits open/close events |
| `ghclient/providers/assistant.py` | Google OAuth (installed-app flow) + Assistant text API (gRPC via `gassist-text`) |
| `ghclient/providers/cast.py` | Cast discovery (mDNS) and control (`pychromecast`), TTS |
| `ghclient/providers/homeassistant.py` | Home Assistant REST |
| `ghclient/autostart.py` | HKCU Run key |
| `ghclient/web/` | UI: vanilla HTML/CSS/JS, no build step |

## Key behaviors
- **Shutdown:** the power watcher runs matching steps *synchronously* inside `WM_QUERYENDSESSION`, bounded to ~12 s, while Windows shows a block reason.
- **Sign-in:** `--autostart`, plus a per-session marker, makes *PC turns on* fire exactly once per Windows sign-in.
- **Threading:** steps run on a small thread pool. Shutdown and sleep wait for completion; other events don't block.
- **Validation in one place:** `model.py` is used by the API, by import and by the tests.
- **Upgrades:** asset URLs carry the version and responses are `no-cache`, so the window never runs a stale UI.

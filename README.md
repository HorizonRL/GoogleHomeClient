<div align="center">

<img src="docs/assets/logo.png" width="96" alt="Home Client for PC">

# Home Client for PC

**Control your Google Home devices from Windows, and automate them from what your PC is doing.**

[![CI](https://github.com/HorizonRL/GoogleHomeClient/actions/workflows/ci.yml/badge.svg)](https://github.com/HorizonRL/GoogleHomeClient/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2ec4b6.svg)](LICENSE)
![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078d4.svg)
![Python](https://img.shields.io/badge/python-3.12%2B-3776ab.svg)
[![Docs](https://img.shields.io/badge/docs-MkDocs%20Material-526cfe.svg)](docs/index.md)

[Install](#-install) · [Features](#-features) · [Automations](#-automations) · [Documentation](#-documentation) · [Development](#-development)

<img src="docs/assets/screenshots/home.png" alt="Home dashboard" width="860">

</div>

---

## ✨ Features

| | |
|---|---|
| 🗣️ **Ask Google Home** | Type any command, such as *"turn off the living room lights"*, or use one-click quick-command tiles. |
| 🔊 **Speaker control** | Volume, mute, playback and spoken messages for Google Home / Nest speakers and Chromecasts on your LAN. No cloud setup needed. |
| ⚡ **PC-event automations** | One or more triggers (**power on/off, sleep/wake, app open/close**) run an ordered list of steps. |
| 🏠 **Integrations** | Google Assistant, Cast, Home Assistant and webhooks (IFTTT, Node-RED, …). |
| 💾 **Backup & restore** | Export/import as JSON (merge or replace) plus automatic daily snapshots. Secrets are never exported. |
| 🔒 **Local & private** | Runs on your PC only: UI on `127.0.0.1`, no telemetry and no account of its own. |
| 🧰 **Production-ready** | Standalone exe, per-user installer/uninstaller, tray app, crash logging, test suite, CI. |

## 📦 Install

```powershell
# from a release zip (or a local build: .\packaging\build.ps1)
powershell -ExecutionPolicy Bypass -File .\HomeClient\Install.ps1
```

The installer needs **no admin rights**. It installs to `%LOCALAPPDATA%\Programs\HomeClient`, adds Start menu and desktop shortcuts and an entry in **Settings → Apps**, then starts the app. To upgrade, rerun it; your data is kept.

Then:
1. Speakers on your network appear automatically.
2. For lights, plugs, TVs and other devices, connect **Google Assistant** (one-time, ~5 min): see the [setup guide](docs/guide/integrations.md#google-assistant).
3. Turn on **Settings → General → Start with Windows** so *PC turns on* automations fire at sign-in.

## ⚡ Automations

<img src="docs/assets/screenshots/editor.png" alt="Automation editor" width="760">

Pick **one or more triggers**. When **any** of them fires, the **steps** run in order and stop at the first failure.

| Triggers | Steps |
|---|---|
| PC turns on · PC shuts down · PC goes to sleep · PC wakes up · App opens · App closes | Assistant command · Speaker control · Home Assistant service · Webhook · Wait |

Text fields support `{app}`, `{event}`, `{computer}` and `{time}`. Each automation has an optional delay and cooldown, plus **Test**, **Run now** and **Simulate event** for trying things without rebooting. On shutdown, Windows waits while the steps finish.

<details>
<summary><b>More screenshots</b></summary>

| Automations | Activity | Settings |
|---|---|---|
| <img src="docs/assets/screenshots/automations.png" width="280"> | <img src="docs/assets/screenshots/activity.png" width="280"> | <img src="docs/assets/screenshots/settings.png" width="280"> |

</details>

## 📚 Documentation

Full docs live in [`docs/`](docs/index.md) as an [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) site, ready for **Read the Docs** (`.readthedocs.yaml` included).

| Getting started | User guide | Reference |
|---|---|---|
| [Installation](docs/installation.md) | [Dashboard](docs/guide/dashboard.md) | [Configuration & files](docs/reference/configuration.md) |
| [Quick start](docs/quickstart.md) | [Automations](docs/guide/automations.md) | [REST API](docs/reference/api.md) |
| | [Integrations](docs/guide/integrations.md) | [Command line](docs/reference/cli.md) |
| | [Backup & restore](docs/guide/backup.md) | [Architecture](docs/development/architecture.md) |
| | [Troubleshooting](docs/guide/troubleshooting.md) | [Building & releasing](docs/development/building.md) |

Preview locally:
```powershell
.\.venv\Scripts\python -m pip install -r docs\requirements.txt
.\.venv\Scripts\python -m mkdocs serve
```

## 🛠 Development

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m ghclient --no-tray     # run from source
.\.venv\Scripts\python -m pytest                  # tests
.\packaging\build.ps1                             # exe + zip in dist\
```

```
ghclient/      app (FastAPI server, engine, watchers, providers, web UI)
packaging/     build.ps1, PyInstaller spec, Install.ps1 / Uninstall.ps1
tests/         pytest suite
docs/          documentation site
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) and [SECURITY.md](SECURITY.md).

## ⚠️ Notes
- The Google Assistant integration uses Google's **experimental** Assistant SDK, with your own Google Cloud OAuth client. Google may limit it as Assistant moves to Gemini. Speaker, Home Assistant and webhook features don't depend on it.
- Google Home's own routines can't be read or started by third-party apps, so automations here carry their own steps.

## 📄 License

[MIT](LICENSE) © 2026 Ofek Harel

*"Google", "Google Home", "Google Assistant", "Chromecast" and "Nest" are trademarks of Google LLC. This project is not affiliated with or endorsed by Google.*

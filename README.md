# Home Client for PC

A Windows desktop app for your Google Home devices (not affiliated with Google):

1. **Control Google Home from your PC.** It has a dashboard with an "Ask Google Home" command bar, one-click quick commands, and live speaker cards (volume, mute, play/pause, skip, stop, say a message). It can also show Home Assistant device tiles.
2. **React to PC events.** Each automation pairs a PC event with a list of steps that run in order.

| Event | How it's detected |
|---|---|
| PC powered on | The app starts at Windows sign-in (enable *Start with Windows*) |
| PC powered off | `WM_QUERYENDSESSION`: shutdown, restart or sign-out. Windows waits (up to ~12 s) while the steps run and shows "Sending shutdown events to Google Home…". |
| App opened / closed | Process list polling (default every 2 s), matched by exe name, e.g. `spotify.exe` |
| PC sleep / wake | `WM_POWERBROADCAST` |

Step types:

- **Assistant command**: any Google Home command, e.g. "turn off the office lights" or "set the bedroom lights to 20%".
- **Speaker control (Cast, local network)**: volume, mute, play, pause, next, stop, say a message, play a media URL.
- **Home Assistant service** (optional), e.g. `light.turn_off`.
- **Webhook**: generic HTTP call (IFTTT, Node-RED, etc.).
- **Wait**.

Text fields can use `{app}`, `{event}`, `{computer}` and `{time}`. Each automation also has a delay and a "don't repeat within" cooldown. Steps stop at the first failure, and every run is logged in **Activity**. **Simulate event**, **Run now** and per-step **Test** let you check automations without rebooting.

### Why not trigger Google Home routines/automations?
Google doesn't expose Google Home automations to third-party apps. They can't be listed or read, and the Assistant API won't start household automations, even by their voice starter. That's why automations here carry their own steps, which run directly against your devices.

## Install & run

### Build
```powershell
.\packaging\build.ps1
```
This runs the tests and then builds `dist\HomeClient\HomeClient.exe`, a standalone app that doesn't need Python. It also makes `dist\HomeClient-<version>-win64.zip`, which you can copy to another PC.

### Install (per user, no admin rights)
```powershell
powershell -ExecutionPolicy Bypass -File .\dist\HomeClient\Install.ps1
```
The installer:
- copies the app to `%LOCALAPPDATA%\Programs\HomeClient`
- adds Start menu and desktop shortcuts
- registers the app in **Settings → Apps**, so you can uninstall it there
- starts the app

To upgrade, build again and rerun `Install.ps1`. It closes the running app, and your settings and automations are kept.

To uninstall, use Settings → Apps, or run `Uninstall.ps1` in the install folder. Your data is kept unless you add `-RemoveData`.

### Use
The app opens as an app window (Edge `--app`) and stays in the tray. Closing the window doesn't stop it; use tray → Quit. Turn on **Settings → General → Start with Windows** so the *PC powered on* event works.

### Development
Run `.\.venv\Scripts\python -m ghclient` (`--no-tray`, `--no-window`, `--port N`) and the tests with `.\.venv\Scripts\python -m pytest`.

## Connecting to Google

### Speakers (Cast): works out of the box
Google Home, Nest speakers and Chromecasts on your LAN are discovered automatically (mDNS). If discovery is blocked, add their IPs in Settings.

### Google Assistant: device control
This uses the Google Assistant SDK text API.

1. In the Google Cloud console create a project and enable **Google Assistant API**.
2. Configure the OAuth consent screen (External, Testing) and add your Google account as a test user. The app name must not contain "Google".
3. Create **Credentials → OAuth client ID → Desktop app**, then download the JSON.
4. In the app: **Settings → Google Assistant → Upload JSON → Sign in** with the account that owns your Google Home.

Device commands often succeed without a text reply. Check the device, or the Activity page, to confirm.

> ⚠️ Google marks the Assistant SDK as experimental and is moving Assistant to Gemini (2026). If Google limits it, the Cast, Home Assistant and Webhook steps still work.

### Home Assistant (optional)
Settings → Home Assistant: enter the URL and a long-lived access token. Devices then appear on the dashboard and become available as steps.

## Saving, backup & restore
- Every change is saved immediately to `config.json` in the data folder (atomic write, so a crash never leaves a half-written file).
- A copy of the config is kept for each of the last 7 days in `backups\`.
- **Settings → Backup & restore** exports automations, quick commands and settings to a JSON file and imports it again. Import can **merge** (add or update by id) or **replace** everything. A file is fully validated before anything changes. Exports never contain passwords or tokens.

## Data & security
- Config, OAuth tokens and logs are in `%APPDATA%\GoogleHomeClient` (override with `GHC_DATA_DIR`). They're stored unencrypted, readable by your Windows user.
- Crashes and errors are written to `ghclient.log` in the data folder (rotated, max ~3 MB).
- The UI/API listens on `127.0.0.1:8765` only. If another program takes that port, the app moves to a free one and remembers it. It rejects foreign `Host` headers and requires a custom header on every write, so other websites can't drive it.

## Layout
```
ghclient/
  app.py            wiring, single-instance, window, CLI, sign-in detection
  model.py          validation + backup export/import
  winenv.py         frozen-exe detection, free ports, sign-in time
  engine.py         events → automation steps
  server.py         REST API + SSE activity stream
  providers/        assistant.py, cast.py, homeassistant.py
  watchers/         processes.py (app open/close), power.py (shutdown/sleep)
  autostart.py      HKCU Run key
  tray.py           tray icon
  web/              UI (vanilla HTML/CSS/JS)
packaging/          build.ps1, PyInstaller spec, prepare.py (icon + version), Install.ps1, Uninstall.ps1
tests/              pytest suite (python -m pytest)
```

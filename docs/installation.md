# Installation

## Requirements
- Windows 10 (1809+) or Windows 11, 64-bit
- Microsoft Edge or Google Chrome (used for the app window)
- Google Home / Nest speakers or Chromecasts on the same network (for speaker features)

## Install from a release zip

1. Download `HomeClient-<version>-win64.zip` and extract it anywhere.
2. In the extracted `HomeClient` folder, run:

    ```powershell
    powershell -ExecutionPolicy Bypass -File .\Install.ps1
    ```

The installer runs **for your user only (no admin rights)**:

- copies the app to `%LOCALAPPDATA%\Programs\HomeClient`
- adds **Start menu** and **desktop** shortcuts (use `-NoDesktopShortcut` to skip the desktop one)
- registers the app in **Settings → Apps**, so you can uninstall it there
- starts the app (use `-NoLaunch` to skip)

!!! tip "Turn on Start with Windows"
    Open **Settings → General → Start with Windows**. The *PC turns on* trigger fires when the app starts at sign-in.

## Build from source

```powershell
git clone https://github.com/HorizonRL/GoogleHomeClient.git
cd GoogleHomeClient
python -m venv .venv
.\packaging\build.ps1
powershell -ExecutionPolicy Bypass -File .\dist\HomeClient\Install.ps1
```

`build.ps1` installs dependencies, runs the tests and builds `dist\HomeClient\HomeClient.exe` plus a distributable zip. See [Building & releasing](development/building.md).

## Upgrade
Run `Install.ps1` from the newer version. It closes the running app, replaces the files and restarts it. Your automations and settings are kept, because they live in `%APPDATA%\GoogleHomeClient`, not in the install folder.

## Uninstall
Use **Settings → Apps → Home Client for PC → Uninstall**, or run:

```powershell
powershell -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\Programs\HomeClient\Uninstall.ps1"
```

Your data is kept. Add `-RemoveData` to delete it too, but [export a backup](guide/backup.md) first if you might want it back.

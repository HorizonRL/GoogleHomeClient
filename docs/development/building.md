# Building & releasing

## Build
```powershell
.\packaging\build.ps1            # deps → tests → icon/version → PyInstaller → zip
.\packaging\build.ps1 -SkipTests
```

| Output | What |
|---|---|
| `dist\HomeClient\HomeClient.exe` | Standalone app folder (one-folder build: fast start, fewer antivirus false positives) |
| `dist\HomeClient-<version>-win64.zip` | The app folder plus `Install.ps1`/`Uninstall.ps1`, ready to share |

Pipeline files in `packaging/`:

| File | Role |
|---|---|
| `build.ps1` | Orchestrates the build. Closes a copy running from `dist\` first. |
| `prepare.py` | Draws `app.ico` and writes the exe version resource from `__version__` |
| `HomeClient.spec` | PyInstaller spec (hidden imports for uvicorn, zeroconf, pychromecast, Assistant protos) |
| `Install.ps1` / `Uninstall.ps1` | Per-user install, shortcuts, Settings → Apps entry |

## Tests
```powershell
.\.venv\Scripts\python -m pytest
```
The suite covers validation, backups and migrations, the engine (multi-trigger matching, placeholders, cooldown, failure stop) and the API (security guard, CRUD, backup round-trip). Tests use a temporary data folder and never touch your real config.

## Docs
```powershell
.\.venv\Scripts\python -m pip install -r docs\requirements.txt
.\.venv\Scripts\python -m mkdocs serve          # live preview at http://127.0.0.1:8000
.\.venv\Scripts\python -m mkdocs build --strict # what CI and Read the Docs run
```
The repo includes `.readthedocs.yaml`, so importing it on [readthedocs.org](https://readthedocs.org) publishes the docs. Hosting docs for a **private** repo needs Read the Docs for Business; alternatively, make the repo public.

## Release
1. Bump `__version__` in `ghclient/__init__.py` and update `CHANGELOG.md`.
2. Commit, then tag and push:

    ```powershell
    git tag v1.2.0
    git push origin v1.2.0
    ```

3. The **Release** workflow builds on Windows, runs the tests and attaches the zip to a GitHub Release.

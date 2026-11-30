# Contributing

## Setup
```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m ghclient --no-tray      # run from source
.\.venv\Scripts\python -m pytest                   # tests
```

## Guidelines
- Keep the app **Windows-only and dependency-light**. The UI is vanilla HTML, CSS and JS, with no build step.
- Validation lives in `ghclient/model.py`, and the API and import paths reuse it. Don't validate in two places.
- Every change to the config format needs a migration in `Config._migrate()` and a test.
- Add or update tests for behavior changes, and keep `python -m pytest` green.
- Update `CHANGELOG.md` under an "Unreleased" heading.

## Docs
```powershell
.\.venv\Scripts\python -m pip install -r docs\requirements.txt
.\.venv\Scripts\python -m mkdocs serve            # http://127.0.0.1:8000
```

## Releasing
1. Bump `__version__` in `ghclient/__init__.py` and move the changelog entries under the new version.
2. Run `.\packaging\build.ps1` (runs the tests, then builds the exe and zip).
3. Tag the commit `vX.Y.Z` and push the tag. CI attaches the zip to a GitHub Release.

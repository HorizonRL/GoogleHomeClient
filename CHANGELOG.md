# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [1.2.0] - 2026-11-29
### Added
- Automations can have **multiple triggers**. Any one of them runs the steps.
- "App opens" and "App closes" triggers accept several apps each.

### Changed
- Backup format v2 (`triggers` list). v1 backups and old configs are converted automatically.

## [1.1.0] - 2026-11-29
### Added
- **Backup & restore:** export and import automations, quick commands and settings as JSON (merge or replace). Exports never include secrets.
- Daily config snapshots (last 7 days) in `backups\`.
- Standalone build (PyInstaller), per-user installer and uninstaller, and an entry in Settings → Apps.
- Automatic port fallback when 8765 is in use.
- Crash logging for the main and background threads.
- Test suite (pytest).

### Changed
- The app is renamed **Home Client for PC** and has its own icon.
- Automations are plain ordered step lists. Triggering Google Home routines was removed, because Google doesn't expose them to third-party apps.

### Fixed
- Webhook bodies with JSON braces broke placeholder substitution.
- The app window could run stale cached JavaScript after an upgrade.

## [1.0.0] - 2026-11-29
### Added
- First release: dashboard with an Assistant command bar, quick commands and Cast speaker control.
- Automations triggered by PC power on/off, sleep/wake and app open/close.
- Google Assistant SDK sign-in, Home Assistant and webhook integrations.
- Live activity feed and tray icon.

[1.2.0]: https://github.com/HorizonRL/GoogleHomeClient/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/HorizonRL/GoogleHomeClient/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/HorizonRL/GoogleHomeClient/releases/tag/v1.0.0

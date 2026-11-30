# Backup & restore

![Settings](../assets/screenshots/settings.png){ .screenshot }

## Saving
Every change is saved **immediately** to `config.json` in the data folder (`%APPDATA%\GoogleHomeClient`). Writes are atomic: the file is written to a temporary copy and then swapped in, so a crash can't leave it half-written.

## Automatic daily snapshots
On startup the app keeps a copy of the config for each of the **last 7 days** in `%APPDATA%\GoogleHomeClient\backups\config-YYYY-MM-DD.json`. To roll back, quit the app, copy a snapshot over `config.json`, and start the app again.

## Export
**Settings → Backup & restore → Export to file** downloads `google-home-client-backup-YYYY-MM-DD.json` with:

- automations
- quick commands
- settings: app check interval, paused state, Assistant language, Cast settings, Home Assistant URL

**Never included:** the Google OAuth client, Google sign-in token and Home Assistant token. Re-enter those on a new PC.

## Import
Choose the mode, then **Import from file**:

| Mode | Effect |
|---|---|
| **Merge with current** | Adds new automations and quick commands, and updates ones with the same id. Settings are untouched. |
| **Replace everything** | Replaces all automations and quick commands, and applies the file's settings. |

The whole file is validated **before** anything changes, so a broken or foreign file changes nothing and the error tells you which automation is wrong. Files from older versions are converted automatically. Files from a *newer* version are rejected with a message to update the app.

## File format
```json
{
  "format": "google-home-client-backup",
  "version": 2,
  "app_version": "1.2.0",
  "exported_at": "2026-11-29T18:00:00+00:00",
  "automations": [
    {
      "id": "r-1a2b3c4d5e",
      "name": "Lights off on shutdown",
      "enabled": true,
      "triggers": [{ "type": "pc_power_off" }, { "type": "pc_sleep" }],
      "delay_sec": 0,
      "cooldown_sec": 0,
      "actions": [{ "type": "assistant", "command": "turn off the office lights" }]
    }
  ],
  "quick_commands": [{ "id": "qc-lights-on", "label": "Lights on", "icon": "bulb", "command": "turn on the lights" }],
  "settings": { "process_poll_interval": 2, "assistant": { "language": "en-US" } }
}
```
See [Configuration & files](../reference/configuration.md) for every field.

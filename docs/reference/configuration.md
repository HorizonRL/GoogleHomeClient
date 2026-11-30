# Configuration & files

## Data folder
`%APPDATA%\GoogleHomeClient`. Override it with the `GHC_DATA_DIR` environment variable, which is useful for testing.

| File | Contents |
|---|---|
| `config.json` | Automations, quick commands and settings (below) |
| `backups\config-YYYY-MM-DD.json` | Daily snapshots, last 7 days |
| `client_secret.json` | Google OAuth client (uploaded in Settings) |
| `credentials.json` | Google sign-in token |
| `ghclient.log` (+ `.1`, `.2`) | Log, rotated at 1 MB |
| `session.json` | Marks that *PC turns on* already fired for this sign-in |

Secrets are stored unencrypted, readable only by your Windows user. See [Security](../about/security.md).

## Install folder
`%LOCALAPPDATA%\Programs\HomeClient`: `HomeClient.exe`, its runtime files, `Install.ps1` and `Uninstall.ps1`. No user data is stored here.

## Registry
| Key | Purpose |
|---|---|
| `HKCU\Software\Microsoft\Windows\CurrentVersion\Run\GoogleHomeClient` | Start with Windows (`"…\HomeClient.exe" --autostart`) |
| `HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\HomeClient` | Settings → Apps entry |

## `config.json`

| Key | Type | Default | Meaning |
|---|---|---|---|
| `port` | int | `8765` | Local UI port. Changed automatically if it's taken. |
| `process_poll_interval` | float | `2.0` | Seconds between app open/close checks (0.5–30) |
| `automations_paused` | bool | `false` | Pause all automations |
| `assistant.language` | string | `en-US` | Assistant language code |
| `cast.enabled` | bool | `true` | Speaker discovery on/off |
| `cast.known_hosts` | string[] | `[]` | Extra speaker IPs |
| `homeassistant.url` / `.token` | string | `""` | Home Assistant connection |
| `quick_commands` | object[] | 3 samples | `{id, label, icon, command}` |
| `rules` | object[] | `[]` | Automations (below) |

### Automation object
```json
{
  "id": "r-1a2b3c4d5e",
  "name": "Movie mode",
  "enabled": true,
  "triggers": [
    { "type": "app_open", "app": "vlc.exe" },
    { "type": "pc_resume" }
  ],
  "delay_sec": 0,
  "cooldown_sec": 60,
  "actions": [
    { "type": "assistant", "command": "dim the living room lights to 20%" },
    { "type": "cast", "device": "Kitchen speaker", "op": "volume", "value": 35 },
    { "type": "ha_service", "service": "light.turn_off", "entity_id": "light.desk" },
    { "type": "webhook", "method": "POST", "url": "https://example.com/hook", "body": "{\"app\": \"{app}\"}" },
    { "type": "wait", "seconds": 2 }
  ]
}
```

**Trigger types:** `pc_power_on`, `pc_power_off`, `pc_sleep`, `pc_resume`, `app_open`, `app_close`. App triggers need `app`.

**Step types and fields:**

| `type` | Fields |
|---|---|
| `assistant` | `command` |
| `cast` | `device` (name or id), `op` (`volume`, `volume_up`, `volume_down`, `mute`, `unmute`, `play`, `pause`, `stop`, `next`, `previous`, `say`, `play_url`), `value` |
| `ha_service` | `service` (`domain.service`), `entity_id` (optional) |
| `webhook` | `method` (`GET`/`POST`/`PUT`), `url`, `body`, `content_type` (optional, default `application/json`) |
| `wait` | `seconds` (0–600) |

Edit `config.json` only while the app is closed; prefer the UI or [import](../guide/backup.md).

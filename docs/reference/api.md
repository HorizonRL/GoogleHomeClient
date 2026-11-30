# REST API

The UI talks to a local JSON API at `http://127.0.0.1:8765`. You can use it from scripts on the same PC.

!!! info "Rules for every request"
    - **Host** must be `127.0.0.1` or `localhost`. Anything else gets `403`, which blocks DNS rebinding.
    - Every **non-GET** request needs the header `X-GHC: 1`. Without it you get `403`, which blocks cross-site requests.
    - Errors return `{"detail": "message"}` with status `400`/`404`/`409`/`502`.

```powershell
# Example: run an automation from a script
$h = @{ "X-GHC" = "1" }
$rule = (Invoke-RestMethod http://127.0.0.1:8765/api/rules) | Where-Object name -eq "Movie mode"
Invoke-RestMethod -Method Post -Headers $h "http://127.0.0.1:8765/api/rules/$($rule.id)/run"
```

## App
| Method | Path | Description |
|---|---|---|
| GET | `/api/state` | Version, name, data folder, trigger types, integration status, settings |
| PUT | `/api/settings` | `{automations_paused?, process_poll_interval?, start_with_windows?}` |
| GET | `/api/processes` | Running user apps `[{name, exe}]` |
| GET | `/api/activity?limit=200` | Recent activity items |
| GET | `/api/activity/stream` | Server-Sent Events: one activity item per `data:` line |

## Automations
| Method | Path | Description |
|---|---|---|
| GET | `/api/rules` | All automations |
| POST | `/api/rules` | Create (body: [automation object](configuration.md#automation-object) without `id`) |
| PUT | `/api/rules/{id}` | Update (partial body merged, then validated) |
| DELETE | `/api/rules/{id}` | Delete |
| POST | `/api/rules/{id}/run` | Run its steps now |
| POST | `/api/events/simulate` | `{type, app?}`: fire a trigger as if it happened |
| POST | `/api/actions/test` | Body: one step object; runs it now |

## Commands & devices
| Method | Path | Description |
|---|---|---|
| POST | `/api/assistant/command` | `{command}` → `{reply}` |
| GET / PUT | `/api/quick-commands` | List / replace quick commands |
| GET | `/api/cast/devices` | Speakers with live status |
| POST | `/api/cast/connect` | Connect to all speakers (fills in status) |
| POST | `/api/cast/rescan` | `{enabled?, known_hosts?}`: save and rediscover |
| POST | `/api/cast/{id}/control` | `{op, value?}`: see step operations |
| GET | `/api/ha/entities` | Home Assistant entities |
| POST | `/api/ha/toggle` | `{entity_id}` |
| PUT | `/api/ha/settings` | `{url, token?, clear?}` |
| POST | `/api/ha/test` | Check the connection |

## Google Assistant setup
| Method | Path | Description |
|---|---|---|
| POST | `/api/assistant/client-secret` | `{content}`: OAuth client JSON text |
| POST | `/api/assistant/signin` | Start browser sign-in |
| POST | `/api/assistant/signout` | Forget the token |
| PUT | `/api/assistant/settings` | `{language}` |

## Backup
| Method | Path | Description |
|---|---|---|
| GET | `/api/backup` | Download a backup (see [format](../guide/backup.md#file-format)) |
| POST | `/api/backup` | `{backup, mode: "merge" \| "replace"}` → counts |

# Automations

An automation is **one or more triggers** plus **a list of steps**. When *any* trigger happens, the steps run in order.

![Automation editor](../assets/screenshots/editor.png){ .screenshot }

## Triggers

| Trigger | Fires when | Notes |
|---|---|---|
| **PC turns on** | The app starts at Windows sign-in | Needs **Start with Windows**. Fires once per sign-in, even if you restart the app. |
| **PC shuts down** | Shutdown, restart or sign-out | Windows waits up to ~12 s for the steps and shows *"Sending shutdown events to Google Home…"*. |
| **PC goes to sleep** | Sleep or hibernate | Windows allows only ~2–4 s, so keep these steps short. |
| **PC wakes up** | Resume from sleep | The app waits for the network before running steps. |
| **App opens** | A program starts | One or more process names, e.g. `vlc.exe, spotify.exe` |
| **App closes** | A program exits | Same as above |

**App names** are matched by process name, ignoring case; `.exe` is added if missing. Use **Pick running app** to choose from what's running now. Apps that are already running when the app starts don't count as "opened".

!!! example "One automation, many triggers"
    *Lights off* with triggers **PC shuts down** + **PC goes to sleep** turns the lights off on either.

## Steps

| Step | Fields | Example |
|---|---|---|
| **Assistant command** | Command text | `dim the living room lights to 20%` |
| **Speaker control** | Speaker name, operation, value | *Kitchen speaker* → *Set volume* → `35` |
| **Home Assistant** | Service, entity | `light.turn_off` · `light.desk` |
| **Webhook** | Method, URL, body | `POST https://example.com/hook` |
| **Wait** | Seconds (0–600) | `5` |

Speaker operations: set volume, volume up/down, mute, unmute, play, pause, stop, next, previous, **say a message**, **play media URL**.

Steps run **in order** and **stop at the first failure**. The failure is shown in **Activity** and as a notification.

### Placeholders
Text fields can include:

| Placeholder | Replaced with |
|---|---|
| `{event}` | The trigger, e.g. `App opened` |
| `{app}` | The process name for app triggers, e.g. `vlc.exe` |
| `{computer}` | This PC's name |
| `{time}` | Current time, `HH:MM` |

Example: speaker **say** → `{app} started on {computer}`. Other braces are left alone, so JSON webhook bodies like `{"app": "{app}"}` work.

## Options
- **Delay before running:** wait N seconds after the trigger. Ignored for shutdown and sleep, where there's no time to wait.
- **Don't repeat within:** cooldown in seconds, useful for apps that restart quickly.
- **Enabled switch:** on each automation card.
- **Pause automations:** tray menu or the sidebar switch. Pauses everything.

## Testing
- **Test** on a step runs just that step now.
- **▶ Run now** on an automation runs all its steps (delay skipped).
- **Simulate event** fires a trigger as if it really happened, so it also tests the matching.
- **Activity** shows every event, step and error live, with filters.

## Why not Google Home routines?
Google doesn't let third-party apps list, read or start Google Home automations. The Assistant API ignores even voice starters for household automations. So the steps live in this app and talk to your devices directly, which also means they're backed up with your other settings.

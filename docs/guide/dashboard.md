# Dashboard

![Home dashboard](../assets/screenshots/home.png){ .screenshot }

## Ask Google Home
Type any command you'd say to a Google Home speaker and press ++enter++:

- `turn off the living room lights`
- `set the bedroom lights to 30%`
- `is the front door locked`

The reply, if Google sends one, appears below the bar. Many device commands succeed **without** a text reply. Check the device or the **Activity** page to confirm. Requires [Google Assistant](integrations.md#google-assistant).

## Quick commands
One-click tiles for commands you use often. Click **Edit** to add, rename or remove them. Each tile is a label plus the command it sends.

## Speakers & displays
Every Google Cast device on your network gets a card:

| Control | What it does |
|---|---|
| Volume slider / mute | Sets the device volume |
| ⏮ ⏯ ⏭ ⏹ | Previous, play/pause, next, stop (closes the casting app) |
| 💬 Say | Speaks a short message on the speaker (text-to-speech, up to ~200 characters) |

Cards show what's playing and update every few seconds. Speaker groups (e.g. *Downstairs*) work like single speakers.

## Home Assistant devices
If you connect [Home Assistant](integrations.md#home-assistant-optional), its lights, switches, fans, covers, scenes, scripts and more appear as tiles. Click one to toggle it, or to activate a scene or script.

## Tray icon
- **Double-click**: open the window
- **Pause automations**: events are still logged, but nothing runs
- **Quit**: stop the app (automations stop too)

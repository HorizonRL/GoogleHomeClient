# Quick start

From install to your first automation in about 10 minutes.

## 1. Open the app
Launch **Home Client for PC** from the Start menu. It opens in its own window and puts an icon in the system tray.

- **Closing the window** keeps it running in the tray, so automations keep working.
- **Quit** with tray icon → *Quit*.

## 2. Speakers: nothing to set up
Google Home / Nest speakers and Chromecasts on your network appear under **Home → Speakers & displays** within a few seconds. If one is missing, see [Troubleshooting](guide/troubleshooting.md#a-speaker-doesnt-appear).

## 3. Connect Google Assistant (for lights, plugs, TVs…)
Speaker control works locally. Controlling *other* Google Home devices goes through the Google Assistant API, which needs a one-time setup with your own free Google Cloud project:

1. Follow [Integrations → Google Assistant](guide/integrations.md#google-assistant) to create an OAuth client and download its JSON (about 5 minutes).
2. In the app: **Settings → Google Assistant → Upload JSON → Sign in**, then approve in your browser.
3. Test it on **Home**: type `are the office lights on` and press **Send**.

## 4. Create your first automation
1. **Automations → New automation**.
2. Under **When**, pick one or more triggers, e.g. **PC turns on** and **PC wakes up**.
3. Under **Then run these steps**, add an **Assistant command** such as `turn on the office lights`.
4. Click **Test** on the step to try it right away, then **Save**.

![Automations list](assets/screenshots/automations.png){ .screenshot }

## 5. Make it permanent
- **Settings → General → Start with Windows**, so *PC turns on* fires at every sign-in.
- **Simulate event** (Automations page) fires any trigger without rebooting.
- The **Activity** page shows every event and step result live.

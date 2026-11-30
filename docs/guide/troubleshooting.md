# Troubleshooting

!!! tip "First stop: the Activity page and the log"
    **Activity** shows every event and step with its error. The full log is `%APPDATA%\GoogleHomeClient\ghclient.log`, which also records crashes.

## A speaker doesn't appear
- The PC and speaker must be on the **same network and subnet**. Guest Wi-Fi and "AP isolation" block discovery.
- Allow the app through Windows Firewall when asked (private networks).
- Add the speaker's IP under **Settings → Speakers → Extra speaker IP addresses**, then **Save & rescan**.

## "Google Assistant is not signed in"
Open **Settings → Google Assistant** and sign in. If sign-in fails:

- Your account must be listed under **Audience → Test users** in Google Cloud.
- The OAuth client must be of type **Desktop app**.
- A brand-new client can take a few minutes before Google accepts it.

## A command does nothing / no reply
- Google often returns **no text** for device commands. Check the device itself.
- Phrase it the way you'd say it to a speaker, using the device and room names from the Google Home app.
- Test a question first: `are the office lights on` should list devices.
- Make sure the **language** in Settings matches the command.

## "PC turns on" doesn't fire
- **Settings → General → Start with Windows** must be on.
- It fires once per sign-in. Restarting the app in the same session doesn't fire it again, by design.
- Steps wait for the network, up to 60 s after sign-in.

## "PC shuts down" steps don't finish
Windows gives apps a limited time at shutdown. Keep shutdown steps few and fast: avoid **Wait** steps and slow webhooks.

## An app trigger doesn't fire
- Use the **process name** (see Task Manager → Details), e.g. `Spotify.exe`, not the window title.
- The app must have *started after* this app was running; already-running apps are the baseline.
- Lower **Settings → General → App check interval** for faster detection (1 s).

## The window doesn't open
Double-click the tray icon. If it still doesn't open, the app uses Edge or Chrome in "app mode", so make sure one of them is installed. The UI is also available in any browser at `http://127.0.0.1:8765`, or on the port shown in the log if 8765 was taken.

## Reset everything
Quit the app, rename `%APPDATA%\GoogleHomeClient` (or restore a file from its `backups\` folder), then start the app again.

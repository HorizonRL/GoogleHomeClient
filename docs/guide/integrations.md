# Integrations

| Integration | Controls | Setup | Runs |
|---|---|---|---|
| [Speakers (Cast)](#speakers-cast) | Speaker volume, playback, spoken messages | None | Local network |
| [Google Assistant](#google-assistant) | Any Google Home device (lights, plugs, TVs, thermostats…) | One-time Google Cloud setup | Google cloud |
| [Home Assistant](#home-assistant-optional) | Anything in Home Assistant | URL + token | Your HA server |
| [Webhooks](#webhooks) | Any HTTP service (IFTTT, Node-RED, Zapier…) | Per step | Wherever you point it |

## Speakers (Cast)
Google Home / Nest speakers, Nest displays, Chromecasts and speaker groups are found automatically through mDNS on your local network.

- **Missing a device?** Settings → Speakers → add its IP address under *Extra speaker IP addresses* → **Save & rescan**.
- **Spoken messages** use Google's public text-to-speech endpoint, so the PC needs internet access for those.

## Google Assistant
This sends text commands to Google Assistant, just like speaking to a speaker. It uses the Google Assistant SDK, so you need your **own** OAuth client. It's free and takes about 5 minutes.

??? abstract "Step-by-step: create the OAuth client"
    1. Open [Google Cloud console](https://console.cloud.google.com/projectcreate) and **create a project** (any name).
    2. Open [Google Assistant API](https://console.cloud.google.com/apis/library/embeddedassistant.googleapis.com) for that project → **Enable**.
    3. Go to **Google Auth Platform → Get started**:
        - App name: anything **without the word "Google"** (Google rejects it), e.g. `PC Home Client`
        - Audience: **External**
        - Contact email: yours → agree to the policy → **Create**
    4. **Audience → Test users → Add users** → add the Google account that owns your Google Home.
    5. **Clients → Create client** → application type **Desktop app** → **Create** → **Download JSON**.

Then, in the app:

1. **Settings → Google Assistant → Upload JSON** and choose the downloaded file.
2. **Sign in** → choose your account → *"Google hasn't verified this app"* → **Continue** → **Allow**.
3. Pick the **language** your commands are in.

!!! warning "Good to know"
    - Device commands often return **no text reply** even when they worked.
    - Google treats the Assistant SDK as experimental and is moving Assistant to Gemini. If Google limits the API, Cast, Home Assistant and webhook steps keep working.
    - Your OAuth client and token are stored only on your PC, and are never included in backups.

## Home Assistant (optional)
1. In Home Assistant: **Profile → Security → Long-lived access tokens → Create token**.
2. In the app: **Settings → Home Assistant** → URL (e.g. `http://homeassistant.local:8123`) + token → **Test** → **Save**.

Devices appear on the dashboard, and automations get a **Home Assistant** step (`domain.service` + optional `entity_id`).

## Webhooks
A **Webhook** step sends an HTTP request: method `GET`, `POST` or `PUT`, a URL, and an optional body (JSON by default). Placeholders work in both the URL and the body. A non-2xx response counts as a failed step.

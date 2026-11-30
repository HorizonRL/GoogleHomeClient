# Security Policy

## Supported versions
Only the latest release receives security fixes.

## Reporting a vulnerability
Please **don't open a public issue**. Report it privately through GitHub's
[private vulnerability reporting](https://github.com/HorizonRL/GoogleHomeClient/security/advisories/new),
or contact the maintainer directly. You'll get a reply within a few days.

## Security model
- The web UI and API listen on **127.0.0.1 only**. Other computers can't reach them.
- Requests with a foreign `Host` header are rejected, which blocks DNS rebinding.
- Every state-changing request needs the custom `X-GHC: 1` header. Browsers send it only after a CORS preflight, which the app never approves, so other websites can't drive the API.
- Secrets (Google OAuth client and token, Home Assistant token) are stored in the user's
  `%APPDATA%\GoogleHomeClient` folder, unencrypted and readable only by that Windows user.
  They're never included in exported backups.
- The app sends data only to the services the user configures (Google, local Cast devices,
  Home Assistant, webhook URLs). It has no telemetry.

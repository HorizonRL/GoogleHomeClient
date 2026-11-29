"""Google Assistant SDK provider.

Sends text commands to Google Assistant as if spoken to a Google Home speaker.
This is how the client controls devices ("turn off the kitchen lights",
"set the bedroom lights to 20%") from automation steps and the command bar.

Setup needs an OAuth "Desktop app" client from a Google Cloud project with the
Google Assistant API enabled (see README).
"""

from __future__ import annotations

import json
import threading
from typing import Any

from .. import DISPLAY_NAME
from ..config import CLIENT_SECRET_PATH, CREDENTIALS_PATH, Config

SCOPES = ["https://www.googleapis.com/auth/assistant-sdk-prototype"]


class AssistantError(RuntimeError):
    pass


class AssistantProvider:
    def __init__(self, config: Config) -> None:
        self.config = config
        self._lock = threading.Lock()
        self._credentials = None
        self._auth_thread: threading.Thread | None = None
        self.auth_error: str | None = None

    # ----- status / auth -------------------------------------------------
    def status(self) -> dict[str, Any]:
        return {
            "client_secret": CLIENT_SECRET_PATH.exists(),
            "signed_in": CREDENTIALS_PATH.exists(),
            "signing_in": bool(self._auth_thread and self._auth_thread.is_alive()),
            "auth_error": self.auth_error,
            "language": self.config.get("assistant", {}).get("language", "en-US"),
        }

    def save_client_secret(self, raw: str) -> None:
        try:
            data = json.loads(raw)
        except ValueError as exc:
            raise AssistantError("The file is not valid JSON.") from exc
        if not isinstance(data, dict) or "installed" not in data:
            raise AssistantError(
                'Expected an OAuth client of type "Desktop app" (JSON with an "installed" section).'
            )
        CLIENT_SECRET_PATH.parent.mkdir(parents=True, exist_ok=True)
        CLIENT_SECRET_PATH.write_text(json.dumps(data), encoding="utf-8")

    def start_sign_in(self) -> None:
        """Run the Google OAuth flow in the default browser (background thread)."""
        if not CLIENT_SECRET_PATH.exists():
            raise AssistantError("Upload your OAuth client secret JSON first.")
        if self._auth_thread and self._auth_thread.is_alive():
            return
        self.auth_error = None
        self._auth_thread = threading.Thread(target=self._sign_in, name="assistant-auth", daemon=True)
        self._auth_thread.start()

    def _sign_in(self) -> None:
        from google_auth_oauthlib.flow import InstalledAppFlow

        try:
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRET_PATH), SCOPES)
            creds = flow.run_local_server(
                host="localhost",
                port=0,
                open_browser=True,
                timeout_seconds=300,
                success_message=f"Signed in. You can close this tab and return to {DISPLAY_NAME}.",
            )
            CREDENTIALS_PATH.write_text(creds.to_json(), encoding="utf-8")
            with self._lock:
                self._credentials = None
        except Exception as exc:  # surfaced in the UI
            self.auth_error = str(exc) or exc.__class__.__name__

    def sign_out(self) -> None:
        with self._lock:
            self._credentials = None
            CREDENTIALS_PATH.unlink(missing_ok=True)

    def _get_credentials(self):
        import google.auth.transport.requests
        import google.oauth2.credentials

        if not CREDENTIALS_PATH.exists():
            raise AssistantError("Google Assistant is not signed in (Settings → Google Assistant).")
        if self._credentials is None:
            self._credentials = google.oauth2.credentials.Credentials.from_authorized_user_file(
                str(CREDENTIALS_PATH), SCOPES
            )
        if not self._credentials.valid:
            self._credentials.refresh(google.auth.transport.requests.Request())
            CREDENTIALS_PATH.write_text(self._credentials.to_json(), encoding="utf-8")
        return self._credentials

    # ----- commands ------------------------------------------------------
    def send(self, command: str) -> str:
        """Send a text command; returns the Assistant's text reply (may be empty)."""
        from gassist_text import TextAssistant

        command = command.strip()
        if not command:
            raise AssistantError("Empty command.")
        language = self.config.get("assistant", {}).get("language", "en-US")
        with self._lock:
            try:
                creds = self._get_credentials()
                with TextAssistant(creds, language_code=language, display=True) as assistant:
                    text, screen_html, _audio = assistant.assist(command)
            except AssistantError:
                raise
            except Exception as exc:
                details = getattr(exc, "details", None)
                msg = (details() if callable(details) else None) or str(exc) or exc.__class__.__name__
                raise AssistantError(f"Assistant request failed: {msg}") from exc
        return text or _html_to_text(screen_html)


def _html_to_text(raw: bytes | None, limit: int = 400) -> str:
    """The Assistant often answers only with screen HTML; reduce it to its visible text."""
    import html
    import re

    if not raw:
        return ""
    s = raw.decode("utf-8", "ignore")
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    s = re.sub(r"\s+", " ", s).strip()
    return s[:limit]

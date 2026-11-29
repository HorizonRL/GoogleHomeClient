"""Optional Home Assistant provider (REST API + long-lived access token)."""

from __future__ import annotations

from typing import Any

import requests

from ..config import Config

CONTROLLABLE = (
    "light", "switch", "fan", "cover", "lock", "climate", "media_player",
    "scene", "script", "input_boolean", "automation", "vacuum", "button",
)


class HomeAssistantError(RuntimeError):
    pass


class HomeAssistantProvider:
    def __init__(self, config: Config) -> None:
        self.config = config

    @property
    def configured(self) -> bool:
        ha = self.config.get("homeassistant", {})
        return bool(ha.get("url") and ha.get("token"))

    def _request(self, method: str, path: str, json: Any = None) -> Any:
        ha = self.config.get("homeassistant", {})
        url, token = (ha.get("url") or "").rstrip("/"), ha.get("token") or ""
        if not url or not token:
            raise HomeAssistantError("Home Assistant is not configured.")
        try:
            resp = requests.request(
                method, f"{url}{path}", json=json, timeout=10,
                headers={"Authorization": f"Bearer {token}"},
            )
        except requests.RequestException as exc:
            raise HomeAssistantError(f"Cannot reach Home Assistant: {exc}") from exc
        if resp.status_code == 401:
            raise HomeAssistantError("Home Assistant rejected the access token.")
        if not resp.ok:
            raise HomeAssistantError(f"Home Assistant error {resp.status_code}: {resp.text[:200]}")
        return resp.json() if resp.content else None

    def test(self) -> str:
        return (self._request("GET", "/api/") or {}).get("message", "OK")

    def entities(self) -> list[dict[str, Any]]:
        out = []
        for st in self._request("GET", "/api/states") or []:
            domain = st["entity_id"].split(".", 1)[0]
            if domain not in CONTROLLABLE:
                continue
            attrs = st.get("attributes", {})
            out.append({
                "entity_id": st["entity_id"],
                "domain": domain,
                "name": attrs.get("friendly_name") or st["entity_id"],
                "state": st.get("state"),
            })
        out.sort(key=lambda e: (e["domain"], e["name"].lower()))
        return out

    def call_service(self, domain: str, service: str, data: dict[str, Any] | None = None) -> None:
        self._request("POST", f"/api/services/{domain}/{service}", json=data or {})

    def toggle(self, entity_id: str) -> None:
        domain = entity_id.split(".", 1)[0]
        if domain in ("scene", "script"):
            self.call_service(domain, "turn_on", {"entity_id": entity_id})
        elif domain == "button":
            self.call_service("button", "press", {"entity_id": entity_id})
        else:
            self.call_service("homeassistant", "toggle", {"entity_id": entity_id})

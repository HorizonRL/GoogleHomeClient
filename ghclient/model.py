"""Validation of user data (automations, quick commands) and backup export/import.

Pure functions: they raise ValueError on bad input and never touch the network.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from . import __version__
from .config import Config, new_id
from .engine import APP_EVENTS, EVENT_TYPES, normalize_app

ACTION_TYPES = {"assistant", "cast", "ha_service", "webhook", "wait"}
BACKUP_FORMAT = "google-home-client-backup"
BACKUP_VERSION = 2  # v2: automations have a "triggers" list (v1 "trigger" is still imported)


def validate_action(action: Any) -> dict[str, Any]:
    if not isinstance(action, dict) or action.get("type") not in ACTION_TYPES:
        kind = action.get("type") if isinstance(action, dict) else type(action).__name__
        raise ValueError(f"Unknown action type: {kind}")
    return dict(action)


def validate_triggers(raw: dict[str, Any]) -> list[dict[str, Any]]:
    """An automation runs when ANY of its triggers fires. Accepts the old single "trigger" too."""
    items = raw.get("triggers")
    if items is None and raw.get("trigger"):
        items = [raw["trigger"]]
    if not isinstance(items, list):
        raise ValueError("Triggers must be a list.")
    triggers, seen = [], set()
    for trig in items:
        ttype = trig.get("type") if isinstance(trig, dict) else None
        if ttype not in EVENT_TYPES:
            raise ValueError(f"Unknown trigger: {ttype}")
        entry: dict[str, Any] = {"type": ttype}
        if ttype in APP_EVENTS:
            app = normalize_app(trig.get("app", ""))
            if not app:
                raise ValueError(f'Choose which app "{EVENT_TYPES[ttype]}" watches.')
            entry["app"] = app
        key = (ttype, entry.get("app"))
        if key not in seen:
            seen.add(key)
            triggers.append(entry)
    if not triggers:
        raise ValueError("Choose at least one trigger.")
    return triggers


def validate_rule(raw: Any, rule_id: str | None = None) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("An automation must be an object.")
    triggers = validate_triggers(raw)
    actions = [validate_action(a) for a in raw.get("actions") or []]
    if not actions:
        raise ValueError("Add at least one step.")
    try:
        delay = max(0.0, float(raw.get("delay_sec") or 0))
        cooldown = max(0.0, float(raw.get("cooldown_sec") or 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("Delay and cooldown must be numbers.") from exc
    return {
        "id": rule_id or raw.get("id") or new_id("r-"),
        "name": str(raw.get("name") or "").strip() or EVENT_TYPES[triggers[0]["type"]],
        "enabled": bool(raw.get("enabled", True)),
        "triggers": triggers,
        "delay_sec": delay,
        "cooldown_sec": cooldown,
        "actions": actions,
    }


def clean_quick_commands(items: Any) -> list[dict[str, Any]]:
    if not isinstance(items, list):
        raise ValueError("Quick commands must be a list.")
    clean = []
    for item in items:
        if not isinstance(item, dict):
            continue
        label, command = str(item.get("label", "")).strip(), str(item.get("command", "")).strip()
        if label and command:
            clean.append({"id": item.get("id") or new_id("qc-"), "label": label,
                          "icon": item.get("icon") or "spark", "command": command})
    return clean


# ----- backup -------------------------------------------------------------
def build_backup(config: Config) -> dict[str, Any]:
    """Everything the user created, minus secrets (OAuth tokens, Home Assistant token)."""
    data = config.snapshot()
    return {
        "format": BACKUP_FORMAT,
        "version": BACKUP_VERSION,
        "app_version": __version__,
        "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "automations": data.get("rules", []),
        "quick_commands": data.get("quick_commands", []),
        "settings": {
            "process_poll_interval": data.get("process_poll_interval"),
            "automations_paused": data.get("automations_paused"),
            "assistant": {"language": data.get("assistant", {}).get("language", "en-US")},
            "cast": data.get("cast", {}),
            "homeassistant": {"url": data.get("homeassistant", {}).get("url", "")},
        },
    }


def apply_backup(config: Config, payload: Any, mode: str = "merge") -> dict[str, int]:
    """Import a backup. mode="merge" adds/updates by id; "replace" swaps everything incl. settings.

    Everything is validated before anything is written, so a bad file changes nothing.
    """
    if mode not in ("merge", "replace"):
        raise ValueError('mode must be "merge" or "replace".')
    if not isinstance(payload, dict) or payload.get("format") != BACKUP_FORMAT:
        raise ValueError("This file is not a backup from this app.")
    if int(payload.get("version") or 0) > BACKUP_VERSION:
        raise ValueError("This backup was made by a newer version of the app. Update the app first.")

    rules = []
    for i, raw in enumerate(payload.get("automations") or []):
        try:
            rules.append(validate_rule(raw))
        except ValueError as exc:
            name = raw.get("name") if isinstance(raw, dict) else None
            raise ValueError(f'Automation #{i + 1}{f" ({name})" if name else ""}: {exc}') from exc
    quick = clean_quick_commands(payload.get("quick_commands") or [])
    settings = payload.get("settings") or {}
    if not isinstance(settings, dict):
        raise ValueError("Invalid settings section.")

    if mode == "replace":
        new_rules, new_quick = rules, quick
    else:
        new_rules = _merge_by_id(config.get("rules", []), rules)
        new_quick = _merge_by_id(config.get("quick_commands", []), quick)

    config.set("rules", new_rules)
    config.set("quick_commands", new_quick)
    if mode == "replace":
        _apply_settings(config, settings)
    return {"automations": len(rules), "quick_commands": len(quick)}


def _merge_by_id(current: list[dict], incoming: list[dict]) -> list[dict]:
    by_id = {item["id"]: item for item in current}
    order = [item["id"] for item in current]
    for item in incoming:
        if item["id"] not in by_id:
            order.append(item["id"])
        by_id[item["id"]] = item
    return [by_id[i] for i in order]


def _apply_settings(config: Config, settings: dict[str, Any]) -> None:
    if "process_poll_interval" in settings:
        try:
            config.set("process_poll_interval", max(0.5, min(30.0, float(settings["process_poll_interval"]))))
        except (TypeError, ValueError):
            pass
    if "automations_paused" in settings:
        config.set("automations_paused", bool(settings["automations_paused"]))
    lang = (settings.get("assistant") or {}).get("language")
    if isinstance(lang, str) and lang.strip():
        config.set("assistant", {**config.get("assistant", {}), "language": lang.strip()})
    cast = settings.get("cast")
    if isinstance(cast, dict):
        hosts = [str(h).strip() for h in cast.get("known_hosts") or [] if str(h).strip()]
        config.set("cast", {"enabled": bool(cast.get("enabled", True)), "known_hosts": hosts})
    url = (settings.get("homeassistant") or {}).get("url")
    if isinstance(url, str):
        config.set("homeassistant", {**config.get("homeassistant", {}), "url": url.strip()})

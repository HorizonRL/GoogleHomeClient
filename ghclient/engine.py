"""Automation engine: PC events in, Google Home actions out.

A rule looks like:
    {
      "id": "r-abc", "name": "Movie mode", "enabled": true,
      "triggers": [{"type": "app_open", "app": "vlc.exe"}, {"type": "pc_resume"}],
      "delay_sec": 0, "cooldown_sec": 10,
      "actions": [
        {"type": "assistant", "command": "dim the living room lights to 20%"},
        {"type": "cast", "device": "Kitchen speaker", "op": "volume", "value": 30},
        {"type": "ha_service", "service": "light.turn_off", "entity_id": "light.desk"},
        {"type": "webhook", "method": "POST", "url": "https://...", "body": "{\"event\": \"{event}\"}"},
        {"type": "wait", "seconds": 2}
      ]
    }

Text fields may use the placeholders {event}, {app}, {computer}, {time}.
"""

from __future__ import annotations

import os
import re
import socket
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime
from typing import Any

import requests

from .activity import activity
from .config import Config

EVENT_TYPES = {
    "pc_power_on": "PC powered on",
    "pc_power_off": "PC shutting down",
    "app_open": "App opened",
    "app_close": "App closed",
    "pc_sleep": "PC going to sleep",
    "pc_resume": "PC woke from sleep",
}

APP_EVENTS = ("app_open", "app_close")


def describe_event(event: dict[str, Any]) -> str:
    label = EVENT_TYPES.get(event["type"], event["type"])
    return f"{label}: {event['app']}" if event.get("app") else label


def normalize_app(name: str) -> str:
    """Rules may say 'Spotify', 'spotify.exe' or a full path; compare on 'spotify.exe'."""
    name = os.path.basename((name or "").strip().strip('"')).lower()
    if name and not name.endswith(".exe"):
        name += ".exe"
    return name


_PLACEHOLDER = re.compile(r"\{(event|app|computer|time)\}")


class Engine:
    def __init__(self, config: Config, assistant, cast, homeassistant) -> None:
        self.config = config
        self.assistant = assistant
        self.cast = cast
        self.homeassistant = homeassistant
        self._pool = ThreadPoolExecutor(max_workers=4, thread_name_prefix="rule")
        self._last_fired: dict[str, float] = {}
        self._lock = threading.Lock()

    # ----- rule matching -------------------------------------------------
    def watched_apps(self) -> set[str]:
        return {
            normalize_app(t.get("app", ""))
            for r in self.config.get("rules", []) if r.get("enabled", True)
            for t in r.get("triggers", []) if t.get("type") in APP_EVENTS
        } - {""}

    @staticmethod
    def _trigger_matches(trig: dict[str, Any], event: dict[str, Any]) -> bool:
        if trig.get("type") != event["type"]:
            return False
        if event["type"] in APP_EVENTS:
            return normalize_app(trig.get("app", "")) == normalize_app(event.get("app", ""))
        return True

    def _matching_rules(self, event: dict[str, Any]) -> list[dict[str, Any]]:
        matches = []
        for rule in self.config.get("rules", []):
            if not rule.get("enabled", True):
                continue
            if any(self._trigger_matches(t, event) for t in rule.get("triggers", [])):
                matches.append(rule)
        return matches

    def handle_event(self, event: dict[str, Any], blocking: bool = False, timeout: float = 15.0) -> None:
        """Dispatch an event. `blocking` is used at shutdown, where we must finish before Windows kills us."""
        rules = self._matching_rules(event)
        is_app_event = event["type"] in APP_EVENTS
        if not rules and is_app_event:
            return  # don't spam the feed with every app start/stop
        activity.add("event", describe_event(event), **({"rules": len(rules)} if rules else {}))
        if self.config.get("automations_paused", False):
            if rules:
                activity.add("system", "Automations are paused; skipped.", rules=[r["name"] for r in rules])
            return
        now = time.monotonic()
        to_run = []
        with self._lock:
            for rule in rules:
                cooldown = float(rule.get("cooldown_sec") or 0)
                last = self._last_fired.get(rule["id"])
                if cooldown and last is not None and now - last < cooldown:
                    activity.add("system", f'"{rule["name"]}" skipped (cooldown {cooldown:g}s)')
                    continue
                self._last_fired[rule["id"]] = now
                to_run.append(rule)
        futures = [self._pool.submit(self.run_rule, rule, event, not blocking) for rule in to_run]
        if blocking and futures:
            wait(futures, timeout=timeout)

    def run_rule(self, rule: dict[str, Any], event: dict[str, Any], honor_delay: bool = True) -> None:
        delay = float(rule.get("delay_sec") or 0)
        if delay and honor_delay:
            time.sleep(delay)
        if event["type"] in ("pc_power_on", "pc_resume"):
            _wait_for_network(timeout=60)
        activity.add("action", f'Running "{rule.get("name", "rule")}"', rule=rule.get("id"))
        for action in rule.get("actions", []):
            if not self.run_action(action, event):
                break

    # ----- actions -------------------------------------------------------
    def run_action(self, action: dict[str, Any], event: dict[str, Any] | None = None) -> bool:
        """Execute one action; returns False if it failed. Errors are reported to the activity feed."""
        event = event or {"type": "manual"}
        ctx = dict(
            event=EVENT_TYPES.get(event["type"], event["type"]),
            app=event.get("app", ""),
            computer=socket.gethostname(),
            time=datetime.now().strftime("%H:%M"),
        )

        def fmt(value: Any) -> str:
            # Replace only our known placeholders, so JSON braces in webhook bodies are left alone.
            return _PLACEHOLDER.sub(lambda m: str(ctx[m.group(1)]), str(value or ""))

        kind = action.get("type")
        try:
            if kind == "assistant":
                text = fmt(action.get("command"))
                reply = self.assistant.send(text)
                activity.add("action", f'Assistant: "{text}"', "success", reply=reply or "(no reply)")
            elif kind == "cast":
                op = action.get("op", "")
                value = fmt(action.get("value")) if op in ("say", "play_url") else action.get("value")
                self.cast.control(action.get("device", ""), op, value)
                activity.add("action", f'Speaker "{action.get("device")}": {op}', "success",
                             **({"value": value} if value not in (None, "") else {}))
            elif kind == "ha_service":
                domain, _, service = (action.get("service") or "").partition(".")
                if not domain or not service:
                    raise ValueError('Service must look like "light.turn_on".')
                data = {"entity_id": action["entity_id"]} if action.get("entity_id") else {}
                self.homeassistant.call_service(domain, service, data)
                activity.add("action", f"Home Assistant: {domain}.{service}", "success",
                             entity=action.get("entity_id"))
            elif kind == "webhook":
                method = (action.get("method") or "POST").upper()
                body = fmt(action.get("body"))
                resp = requests.request(
                    method, fmt(action.get("url")), data=body.encode() if body else None, timeout=10,
                    headers={"Content-Type": action.get("content_type") or "application/json"},
                )
                resp.raise_for_status()
                activity.add("action", f"Webhook {method} → {resp.status_code}", "success")
            elif kind == "wait":
                time.sleep(max(0.0, min(600.0, float(action.get("seconds") or 0))))
            else:
                raise ValueError(f"Unknown action type: {kind}")
            return True
        except Exception as exc:
            activity.add("action", f"{kind} failed: {exc}", "error", action=action)
            return False

    def shutdown(self) -> None:
        self._pool.shutdown(wait=False, cancel_futures=True)


def _wait_for_network(timeout: float) -> None:
    """At boot / wake the network may not be up yet; wait for it before calling Google."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            socket.create_connection(("www.google.com", 443), timeout=3).close()
            return
        except OSError:
            time.sleep(2)

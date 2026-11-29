"""Persistent JSON configuration stored in %APPDATA%/GoogleHomeClient."""

from __future__ import annotations

import copy
import json
import os
import shutil
from datetime import date
import threading
import uuid
from pathlib import Path
from typing import Any

from . import APP_NAME

DATA_DIR = Path(os.environ.get("GHC_DATA_DIR") or Path(os.environ.get("APPDATA", Path.home())) / APP_NAME)
CONFIG_PATH = DATA_DIR / "config.json"
CLIENT_SECRET_PATH = DATA_DIR / "client_secret.json"
CREDENTIALS_PATH = DATA_DIR / "credentials.json"
LOG_PATH = DATA_DIR / "ghclient.log"

DEFAULT_CONFIG: dict[str, Any] = {
    "port": 8765,
    "process_poll_interval": 2.0,
    "automations_paused": False,
    "assistant": {"language": "en-US"},
    "homeassistant": {"url": "", "token": ""},
    "cast": {"enabled": True, "known_hosts": []},
    "quick_commands": [
        {"id": "qc-lights-on", "label": "Lights on", "icon": "bulb", "command": "turn on the lights"},
        {"id": "qc-lights-off", "label": "Lights off", "icon": "bulb-off", "command": "turn off the lights"},
        {"id": "qc-good-night", "label": "Good night", "icon": "moon", "command": "good night"},
    ],
    "rules": [],
}


def new_id(prefix: str = "") -> str:
    return f"{prefix}{uuid.uuid4().hex[:10]}"


class Config:
    """Thread-safe config store. Mutate via `update()` so changes are persisted."""

    def __init__(self, path: Path = CONFIG_PATH) -> None:
        self.path = path
        self._lock = threading.RLock()
        self._data = copy.deepcopy(DEFAULT_CONFIG)
        self.load()

    def load(self) -> None:
        with self._lock:
            if self.path.exists():
                try:
                    stored = json.loads(self.path.read_text(encoding="utf-8"))
                    merged = copy.deepcopy(DEFAULT_CONFIG)
                    for key, value in stored.items():
                        if isinstance(value, dict) and isinstance(merged.get(key), dict):
                            merged[key].update(value)
                        else:
                            merged[key] = value
                    self._data = merged
                    self._migrate()
                except (OSError, ValueError):
                    # Keep the broken file for inspection; start from defaults.
                    self.path.replace(self.path.with_suffix(".broken.json"))
            self.save()

    def _migrate(self) -> None:
        """Drop data from removed features (the routine library and routine actions)."""
        self._data.pop("routines", None)
        for rule in self._data.get("rules", []):
            if "trigger" in rule:  # single trigger -> list (v1.2)
                old = rule.pop("trigger")
                rule.setdefault("triggers", [old] if old else [])
            before = rule.get("actions", [])
            rule["actions"] = [a for a in before if a.get("type") != "routine"]
            if before and not rule["actions"]:
                rule["enabled"] = False  # nothing left to run; the user must add steps
        for qc in self._data.get("quick_commands", []):
            qc.pop("kind", None)

    def daily_snapshot(self, keep: int = 7) -> None:
        """Keep a copy of the config per day in backups/ (last `keep` days)."""
        try:
            folder = self.path.parent / "backups"
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / f"config-{date.today().isoformat()}.json"
            if not target.exists() and self.path.exists():
                shutil.copy2(self.path, target)
            for old in sorted(folder.glob("config-*.json"))[:-keep]:
                old.unlink(missing_ok=True)
        except OSError:
            pass  # snapshots are best-effort

    def save(self) -> None:
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._data, indent=2), encoding="utf-8")
            tmp.replace(self.path)

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            return copy.deepcopy(self._data.get(key, default))

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return copy.deepcopy(self._data)

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self._data[key] = copy.deepcopy(value)
            self.save()

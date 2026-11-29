"""Detects applications opening and closing by polling the process list."""

from __future__ import annotations

import os
import threading
from collections import Counter
from typing import Callable

import psutil


def running_process_names() -> Counter[str]:
    names: Counter[str] = Counter()
    for proc in psutil.process_iter(["name"]):
        name = proc.info.get("name")
        if name:
            names[name.lower()] += 1
    return names


def running_apps() -> list[dict[str, str]]:
    """Running processes that look like user apps (have a window-ish exe outside Windows dirs)."""
    windir = os.environ.get("WINDIR", r"C:\Windows").lower()
    seen: dict[str, dict[str, str]] = {}
    for proc in psutil.process_iter(["name", "exe", "username"]):
        info = proc.info
        name, exe = info.get("name"), info.get("exe")
        if not name or not exe or not info.get("username"):
            continue
        if exe.lower().startswith(windir) or name.lower() in seen:
            continue
        seen[name.lower()] = {"name": name, "exe": exe}
    return sorted(seen.values(), key=lambda a: a["name"].lower())


class ProcessWatcher:
    def __init__(self, emit: Callable[[dict], None], interval: Callable[[], float]) -> None:
        self._emit = emit
        self._interval = interval
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, name="process-watcher", daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        # Baseline: apps already running when we start don't count as "opened".
        previous = set(running_process_names())
        while not self._stop.wait(max(0.5, self._interval())):
            try:
                current = set(running_process_names())
            except Exception:
                continue
            for name in sorted(current - previous):
                self._emit({"type": "app_open", "app": name})
            for name in sorted(previous - current):
                self._emit({"type": "app_close", "app": name})
            previous = current

"""In-memory activity feed (shown live in the UI) mirrored to the log file."""

from __future__ import annotations

import itertools
import logging
import queue
import threading
import time
from collections import deque
from typing import Any

log = logging.getLogger("ghclient")


class Activity:
    def __init__(self, maxlen: int = 500) -> None:
        self._items: deque[dict[str, Any]] = deque(maxlen=maxlen)
        self._lock = threading.Lock()
        self._subscribers: list[queue.Queue] = []
        self._ids = itertools.count(1)

    def add(self, kind: str, message: str, level: str = "info", **details: Any) -> dict[str, Any]:
        item = {
            "id": next(self._ids),
            "ts": time.time(),
            "kind": kind,  # event | action | system
            "level": level,  # info | success | error
            "message": message,
            "details": details,
        }
        getattr(log, "error" if level == "error" else "info")("[%s] %s %s", kind, message, details or "")
        with self._lock:
            self._items.append(item)
            subs = list(self._subscribers)
        for q in subs:
            try:
                q.put_nowait(item)
            except queue.Full:
                pass
        return item

    def recent(self, limit: int = 200) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._items)[-limit:]

    def subscribe(self) -> queue.Queue:
        q: queue.Queue = queue.Queue(maxsize=200)
        with self._lock:
            self._subscribers.append(q)
        return q

    def unsubscribe(self, q: queue.Queue) -> None:
        with self._lock:
            if q in self._subscribers:
                self._subscribers.remove(q)


activity = Activity()

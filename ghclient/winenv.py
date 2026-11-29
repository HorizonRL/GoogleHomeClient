"""Facts about the running environment: frozen exe, sign-in time, free ports."""

from __future__ import annotations

import socket
import sys
import time
from pathlib import Path

def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def executable() -> Path:
    return Path(sys.executable).resolve()


def session_start_time() -> float | None:
    """When the current user signed in to Windows (epoch seconds), or None if unknown."""
    import getpass

    import psutil

    try:
        me = getpass.getuser().lower()
        starts = [u.started for u in psutil.users() if (u.name or "").lower() == me and u.started]
        if starts:
            return max(starts)
    except Exception:
        pass
    # Fallback: explorer.exe starts at sign-in.
    try:
        times = [p.info["create_time"] for p in psutil.process_iter(["name", "create_time"])
                 if (p.info.get("name") or "").lower() == "explorer.exe"]
        return min(times) if times else None
    except Exception:
        return None


def seconds_since_sign_in() -> float | None:
    start = session_start_time()
    return None if start is None else max(0.0, time.time() - start)


def port_is_free(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind((host, port))
            return True
        except OSError:
            return False


def free_port(host: str = "127.0.0.1") -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, 0))
        return s.getsockname()[1]

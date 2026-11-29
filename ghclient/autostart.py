"""Start with Windows via the HKCU Run key. Starting at sign-in is what powers "PC powered on"."""

from __future__ import annotations

import sys
import winreg
from pathlib import Path

from . import winenv

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
VALUE_NAME = "GoogleHomeClient"
LAUNCHER = Path(__file__).resolve().parent.parent / "run.pyw"


def command() -> str:
    """The command Windows runs at sign-in: the installed exe, or pythonw + run.pyw from source."""
    if winenv.is_frozen():
        return f'"{winenv.executable()}" --autostart'
    exe = Path(sys.executable)
    pythonw = exe.with_name("pythonw.exe")
    return f'"{pythonw if pythonw.exists() else exe}" "{LAUNCHER}" --autostart'


def is_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, VALUE_NAME)
            return True
    except OSError:
        return False


def set_enabled(enabled: bool) -> None:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, VALUE_NAME, 0, winreg.REG_SZ, command())
        else:
            try:
                winreg.DeleteValue(key, VALUE_NAME)
            except FileNotFoundError:
                pass


def refresh() -> None:
    """If enabled, point the Run entry at this copy of the app (e.g. after an install or move)."""
    if is_enabled():
        try:
            set_enabled(True)
        except OSError:
            pass

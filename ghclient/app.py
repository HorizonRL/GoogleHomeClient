"""Application wiring: providers, engine, watchers, web server, tray icon."""

from __future__ import annotations

import argparse
import ctypes
import json
import logging
import os
import shutil
import subprocess
import sys
import threading
import webbrowser
from logging.handlers import RotatingFileHandler
from pathlib import Path

import uvicorn

from . import APP_NAME, DISPLAY_NAME, __version__, autostart, winenv
from .activity import activity
from .config import DATA_DIR, LOG_PATH, Config
from .engine import Engine
from .providers.assistant import AssistantProvider
from .providers.cast import CastProvider
from .providers.homeassistant import HomeAssistantProvider
from .watchers.power import PowerWatcher
from .watchers.processes import ProcessWatcher

log = logging.getLogger("ghclient")
ERROR_ALREADY_EXISTS = 183


class App:
    def __init__(self, port: int | None = None) -> None:
        self.config = Config()
        self.config.daily_snapshot()
        self.port = port or self._pick_port()
        self.url = f"http://127.0.0.1:{self.port}/"
        self.assistant = AssistantProvider(self.config)
        self.cast = CastProvider(self.config)
        self.homeassistant = HomeAssistantProvider(self.config)
        self.engine = Engine(self.config, self.assistant, self.cast, self.homeassistant)
        self.process_watcher = ProcessWatcher(
            self.engine.handle_event, lambda: float(self.config.get("process_poll_interval", 2.0))
        )
        self.power_watcher = PowerWatcher(self._on_shutdown, self._on_power_event)
        self._server: uvicorn.Server | None = None

    def _pick_port(self) -> int:
        """Use the saved port; if another program took it, move to a free one and remember it."""
        port = int(self.config.get("port", 8765))
        if not winenv.port_is_free(port):
            new = winenv.free_port()
            log.warning("Port %s is in use; switching to %s", port, new)
            self.config.set("port", new)
            port = new
        return port

    # ----- power events ----------------------------------------------------
    def _on_shutdown(self, reason: str) -> None:
        # Runs inside WM_QUERYENDSESSION: block until the rules are done (bounded).
        self.engine.handle_event({"type": "pc_power_off", "reason": reason}, blocking=True, timeout=12)

    def _on_power_event(self, event: dict) -> None:
        # Windows gives only a couple of seconds before suspending.
        self.engine.handle_event(event, blocking=event["type"] == "pc_sleep", timeout=4)

    # ----- lifecycle -------------------------------------------------------
    def start(self, power_on: bool) -> None:
        from .server import create_app

        activity.add("system", f"{DISPLAY_NAME} {__version__} started")
        config = uvicorn.Config(create_app(self), host="127.0.0.1", port=self.port,
                                log_level="warning", access_log=False, log_config=None)
        self._server = uvicorn.Server(config)
        threading.Thread(target=self._server.run, name="web", daemon=True).start()
        threading.Thread(target=self._start_cast, name="cast-start", daemon=True).start()
        self.process_watcher.start()
        self.power_watcher.start()
        if power_on and _first_start_this_session():
            threading.Thread(target=self.engine.handle_event, args=({"type": "pc_power_on"},),
                             name="power-on", daemon=True).start()

    def _start_cast(self) -> None:
        try:
            self.cast.start()
        except Exception as exc:
            activity.add("system", f"Speaker discovery failed: {exc}", "error")

    def stop(self) -> None:
        self.process_watcher.stop()
        self.power_watcher.stop()
        self.engine.shutdown()
        try:
            self.cast.stop()
        except Exception:
            pass
        if self._server:
            self._server.should_exit = True

    def open_window(self) -> None:
        open_ui(self.url)


def open_ui(url: str) -> None:
    """Open the UI as a chromeless app window (Edge/Chrome --app), falling back to the browser."""
    candidates = [
        shutil.which("msedge"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
    ]
    for exe in candidates:
        if exe and Path(exe).exists():
            subprocess.Popen([exe, f"--app={url}", "--window-size=1280,860"],
                             creationflags=getattr(subprocess, "DETACHED_PROCESS", 0))
            return
    webbrowser.open(url)


def _launched_at_sign_in(args: argparse.Namespace) -> bool:
    """The Run-key entry starts the app with --autostart at Windows sign-in."""
    return bool(args.autostart)


def _first_start_this_session() -> bool:
    """Fire "PC powered on" once per Windows sign-in, even if the app is restarted."""
    session = winenv.session_start_time()
    if session is None:
        return True
    marker = DATA_DIR / "session.json"
    try:
        if abs(float(json.loads(marker.read_text(encoding="utf-8")).get("power_on_session", 0)) - session) < 2:
            return False
    except (OSError, ValueError):
        pass
    try:
        marker.write_text(json.dumps({"power_on_session": session}), encoding="utf-8")
    except OSError:
        pass
    return True


def _saved_port() -> int:
    """Read the port without instantiating Config (which would rewrite the file)."""
    try:
        return int(json.loads((DATA_DIR / "config.json").read_text(encoding="utf-8")).get("port", 8765))
    except (OSError, ValueError, TypeError):
        return 8765


def _setup_logging() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(LOG_PATH, maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)
    if sys.stderr:
        root.addHandler(logging.StreamHandler())

    # A windowed app has no console: make sure crashes (main or background threads) reach the log.
    def log_crash(exc_type, exc, tb):
        logging.getLogger("ghclient").critical("Unhandled error", exc_info=(exc_type, exc, tb))

    sys.excepthook = log_crash
    threading.excepthook = lambda a: log_crash(a.exc_type, a.exc_value, a.exc_traceback)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog=APP_NAME, description=DISPLAY_NAME)
    parser.add_argument("--autostart", action="store_true",
                        help="launched at Windows sign-in: fire the 'PC powered on' event, start in the tray")
    parser.add_argument("--no-window", action="store_true", help="don't open the UI window on start")
    parser.add_argument("--no-tray", action="store_true", help="run without a tray icon (Ctrl+C to quit)")
    parser.add_argument("--port", type=int, help="local UI port (default 8765)")
    args = parser.parse_args(argv)

    _setup_logging()

    # Single instance: a second launch just opens the window of the running one.
    ctypes.windll.kernel32.CreateMutexW(None, False, f"Local\\{APP_NAME}")
    if ctypes.windll.kernel32.GetLastError() == ERROR_ALREADY_EXISTS:
        if not _launched_at_sign_in(args):
            open_ui(f"http://127.0.0.1:{args.port or _saved_port()}/")
        return 0

    at_sign_in = _launched_at_sign_in(args)
    log.info("Starting %s %s (frozen=%s, at_sign_in=%s)", APP_NAME, __version__, winenv.is_frozen(), at_sign_in)
    autostart.refresh()
    app = App(port=args.port)
    app.start(power_on=at_sign_in)
    if not (at_sign_in or args.no_window):
        threading.Timer(1.0, app.open_window).start()

    if args.no_tray:
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
    else:
        from .tray import run_tray

        run_tray(app)  # blocks until "Quit"
    app.stop()
    return 0

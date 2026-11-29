"""Shutdown / sleep / wake detection via a hidden top-level Win32 window.

Windows sends WM_QUERYENDSESSION / WM_ENDSESSION to top-level windows when the
user shuts down, restarts or signs out, and WM_POWERBROADCAST on sleep/wake.
While our shutdown rules run we register a "shutdown block reason" so Windows
shows why it is waiting instead of killing us immediately.
"""

from __future__ import annotations

import ctypes
import threading
from ctypes import wintypes
from typing import Callable

user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WM_DESTROY = 0x0002
WM_CLOSE = 0x0010
WM_QUERYENDSESSION = 0x0011
WM_ENDSESSION = 0x0016
WM_POWERBROADCAST = 0x0218
PBT_APMSUSPEND = 0x0004
PBT_APMRESUMEAUTOMATIC = 0x0012
ENDSESSION_LOGOFF = 0x80000000

LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)


class WNDCLASSW(ctypes.Structure):
    _fields_ = [
        ("style", wintypes.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
        ("cbWndExtra", ctypes.c_int), ("hInstance", wintypes.HINSTANCE), ("hIcon", wintypes.HICON),
        ("hCursor", wintypes.HANDLE), ("hbrBackground", wintypes.HBRUSH),
        ("lpszMenuName", wintypes.LPCWSTR), ("lpszClassName", wintypes.LPCWSTR),
    ]


user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.DefWindowProcW.restype = LRESULT
user32.CreateWindowExW.argtypes = [
    wintypes.DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.DWORD, ctypes.c_int, ctypes.c_int,
    ctypes.c_int, ctypes.c_int, wintypes.HWND, wintypes.HMENU, wintypes.HINSTANCE, wintypes.LPVOID,
]
user32.CreateWindowExW.restype = wintypes.HWND
user32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASSW)]
user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.ShutdownBlockReasonCreate.argtypes = [wintypes.HWND, wintypes.LPCWSTR]
user32.ShutdownBlockReasonDestroy.argtypes = [wintypes.HWND]
user32.DestroyWindow.argtypes = [wintypes.HWND]
user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
kernel32.SetProcessShutdownParameters.argtypes = [wintypes.DWORD, wintypes.DWORD]


class PowerWatcher:
    """`on_shutdown` is called synchronously and should return once its work is done."""

    def __init__(self, on_shutdown: Callable[[str], None], emit: Callable[[dict], None]) -> None:
        self._on_shutdown = on_shutdown
        self._emit = emit
        self._hwnd = None
        self._shutdown_fired = False
        self._wndproc = WNDPROC(self._proc)  # keep a reference so it isn't GC'd
        self._thread = threading.Thread(target=self._run, name="power-watcher", daemon=True)

    def start(self) -> None:
        # Ask to be notified early in the shutdown sequence (default level is 0x280).
        kernel32.SetProcessShutdownParameters(0x3FF, 0)
        self._thread.start()

    def stop(self) -> None:
        if self._hwnd:
            user32.PostMessageW(self._hwnd, WM_CLOSE, 0, 0)

    def _run(self) -> None:
        hinst = kernel32.GetModuleHandleW(None)
        wc = WNDCLASSW()
        wc.lpfnWndProc = self._wndproc
        wc.hInstance = hinst
        wc.lpszClassName = "GoogleHomeClientPowerWatcher"
        user32.RegisterClassW(ctypes.byref(wc))
        # A real (hidden) top-level window: message-only windows don't get these broadcasts.
        self._hwnd = user32.CreateWindowExW(0, wc.lpszClassName, "Home Client power watcher", 0,
                                            0, 0, 0, 0, None, None, hinst, None)
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))

    def _fire_shutdown(self, reason: str) -> None:
        if self._shutdown_fired:
            return
        self._shutdown_fired = True
        user32.ShutdownBlockReasonCreate(self._hwnd, "Sending shutdown events to Google Home…")
        try:
            self._on_shutdown(reason)
        finally:
            user32.ShutdownBlockReasonDestroy(self._hwnd)

    def _proc(self, hwnd, msg, wparam, lparam):
        try:
            if msg == WM_QUERYENDSESSION:
                self._fire_shutdown("logoff" if lparam & ENDSESSION_LOGOFF else "shutdown")
                return 1  # allow the session to end
            if msg == WM_ENDSESSION:
                if not wparam:  # shutdown was cancelled
                    self._shutdown_fired = False
                return 0
            if msg == WM_POWERBROADCAST:
                if wparam == PBT_APMSUSPEND:
                    self._emit({"type": "pc_sleep"})
                elif wparam == PBT_APMRESUMEAUTOMATIC:
                    self._emit({"type": "pc_resume"})
                return 1
            if msg == WM_CLOSE:
                user32.DestroyWindow(hwnd)
                return 0
            if msg == WM_DESTROY:
                user32.PostQuitMessage(0)
                return 0
        except Exception:
            pass
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

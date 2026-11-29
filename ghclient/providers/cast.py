"""Local-network control of Google Home / Nest speakers and Chromecasts (Cast protocol).

Works without any cloud account: volume, mute, playback control and spoken
messages (text-to-speech audio is cast to the speaker).
"""

from __future__ import annotations

import threading
import time
import urllib.parse
from typing import Any
from uuid import UUID

from ..activity import activity
from ..config import Config


class CastError(RuntimeError):
    pass


class CastProvider:
    def __init__(self, config: Config) -> None:
        self.config = config
        self._lock = threading.RLock()
        self._zconf = None
        self._browser = None
        self._casts: dict[UUID, Any] = {}  # uuid -> connected Chromecast

    # ----- discovery -----------------------------------------------------
    def start(self) -> None:
        if not self.config.get("cast", {}).get("enabled", True):
            return
        import pychromecast
        import zeroconf

        with self._lock:
            if self._browser:
                return
            self._zconf = zeroconf.Zeroconf()
            self._browser = pychromecast.discovery.CastBrowser(
                pychromecast.discovery.SimpleCastListener(add_callback=self._on_add),
                self._zconf,
                self.config.get("cast", {}).get("known_hosts") or None,
            )
            self._browser.start_discovery()

    def _on_add(self, uuid: UUID, _service: str) -> None:
        info = self._browser.devices.get(uuid) if self._browser else None
        if info:
            activity.add("system", f"Found speaker: {info.friendly_name}", model=info.model_name)

    def stop(self) -> None:
        with self._lock:
            for cast in self._casts.values():
                try:
                    cast.disconnect(timeout=2)
                except Exception:
                    pass
            self._casts.clear()
            if self._browser:
                self._browser.stop_discovery()
                self._browser = None
            if self._zconf:
                self._zconf.close()
                self._zconf = None

    def rescan(self) -> None:
        self.stop()
        self.start()

    # ----- devices -------------------------------------------------------
    def _infos(self) -> dict[UUID, Any]:
        return dict(self._browser.devices) if self._browser else {}

    def _connect(self, uuid: UUID):
        import pychromecast

        with self._lock:
            cast = self._casts.get(uuid)
            if cast is None:
                info = self._infos().get(uuid)
                if info is None:
                    raise CastError("Speaker is no longer on the network.")
                cast = pychromecast.get_chromecast_from_cast_info(info, self._zconf, tries=2, timeout=5)
                cast.wait(timeout=8)
                self._casts[uuid] = cast
            return cast

    def _resolve(self, device: str):
        """Find a device by uuid or (case-insensitive) friendly name."""
        device = (device or "").strip()
        for uuid, info in self._infos().items():
            if str(uuid) == device or info.friendly_name.lower() == device.lower():
                return self._connect(uuid)
        raise CastError(f'Speaker "{device}" not found on the network.')

    def devices(self) -> list[dict[str, Any]]:
        out = []
        for uuid, info in self._infos().items():
            item = {
                "id": str(uuid),
                "name": info.friendly_name,
                "model": info.model_name,
                "type": info.cast_type,  # audio | cast | group
                "host": info.host,
                "connected": False,
            }
            cast = self._casts.get(uuid)
            if cast is not None and cast.status is not None:
                st = cast.status
                mc = cast.media_controller.status
                item.update({
                    "connected": True,
                    "volume": round((st.volume_level or 0) * 100),
                    "muted": bool(st.volume_muted),
                    "app": st.display_name if not cast.is_idle else None,
                    "player_state": mc.player_state if mc else None,
                    "title": mc.title if mc else None,
                    "artist": mc.artist if mc else None,
                })
            out.append(item)
        out.sort(key=lambda d: (d["type"] == "group", d["name"].lower()))
        return out

    def connect_all(self) -> None:
        """Connect to every discovered speaker so the UI can show live status."""
        for uuid in list(self._infos()):
            if uuid not in self._casts:
                try:
                    self._connect(uuid)
                except Exception:
                    pass

    # ----- control -------------------------------------------------------
    def control(self, device: str, op: str, value: Any = None) -> str:
        cast = self._resolve(device)
        mc = cast.media_controller
        if op == "volume":
            level = max(0, min(100, int(float(value))))
            cast.set_volume(level / 100)
            return f"volume {level}%"
        if op == "volume_up":
            cast.volume_up(0.1)
        elif op == "volume_down":
            cast.volume_down(0.1)
        elif op == "mute":
            cast.set_volume_muted(True)
        elif op == "unmute":
            cast.set_volume_muted(False)
        elif op == "play":
            mc.play()
        elif op == "pause":
            mc.pause()
        elif op == "stop":
            cast.quit_app()
        elif op == "next":
            mc.queue_next()
        elif op == "previous":
            mc.queue_prev()
        elif op == "say":
            self.say(cast, str(value or ""))
        elif op == "play_url":
            url = str(value or "").strip()
            if not url.startswith(("http://", "https://")):
                raise CastError("Media URL must start with http:// or https://")
            mc.play_media(url, _guess_mime(url))
        else:
            raise CastError(f"Unknown speaker operation: {op}")
        return op

    def say(self, cast, text: str) -> None:
        text = text.strip()
        if not text:
            raise CastError("Nothing to say.")
        lang = self.config.get("assistant", {}).get("language", "en-US").split("-")[0]
        # Google Translate's public TTS endpoint; limited to ~200 characters.
        url = "https://translate.google.com/translate_tts?" + urllib.parse.urlencode(
            {"ie": "UTF-8", "client": "tw-ob", "tl": lang, "q": text[:200]}
        )
        cast.media_controller.play_media(url, "audio/mpeg", title=text[:60])
        cast.media_controller.block_until_active(timeout=10)
        time.sleep(0.2)


def _guess_mime(url: str) -> str:
    path = urllib.parse.urlparse(url).path.lower()
    for ext, mime in ((".mp3", "audio/mpeg"), (".wav", "audio/wav"), (".ogg", "audio/ogg"),
                      (".m4a", "audio/mp4"), (".mp4", "video/mp4"), (".webm", "video/webm"),
                      (".jpg", "image/jpeg"), (".png", "image/png"), (".m3u8", "application/x-mpegURL")):
        if path.endswith(ext):
            return mime
    return "audio/mpeg"

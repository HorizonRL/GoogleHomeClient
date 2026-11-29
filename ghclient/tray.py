"""System tray icon."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pystray
from PIL import Image, ImageDraw

from . import DISPLAY_NAME
from .activity import activity

if TYPE_CHECKING:
    from .app import App


def make_icon(size: int = 64) -> Image.Image:
    s = size / 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2 * s, 2 * s, 62 * s, 62 * s], radius=16 * s, fill=(32, 33, 36, 255))
    # house outline
    d.polygon([(32 * s, 12 * s), (52 * s, 30 * s), (12 * s, 30 * s)], fill=(255, 255, 255, 255))
    d.rectangle([17 * s, 29 * s, 47 * s, 50 * s], fill=(255, 255, 255, 255))
    # accent dot: the app's own mark (deliberately not Google's four-colour dots)
    d.ellipse([26.5 * s, 35 * s, 37.5 * s, 46 * s], fill=(46, 196, 182, 255))
    return img


def run_tray(app: "App") -> None:
    def toggle_pause(icon, _item):
        paused = not app.config.get("automations_paused", False)
        app.config.set("automations_paused", paused)
        activity.add("system", "Automations paused" if paused else "Automations resumed")

    def quit_app(icon, _item):
        icon.stop()

    icon = pystray.Icon(
        "GoogleHomeClient",
        make_icon(),
        DISPLAY_NAME,
        menu=pystray.Menu(
            pystray.MenuItem(f"Open {DISPLAY_NAME}", lambda i, _: app.open_window(), default=True),
            pystray.MenuItem("Pause automations", toggle_pause,
                             checked=lambda _item: app.config.get("automations_paused", False)),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", quit_app),
        ),
    )
    icon.run()

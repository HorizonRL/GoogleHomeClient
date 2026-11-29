"""Generate build inputs: the app icon (.ico) and the exe's version resource.

Usage: python packaging/prepare.py <build_dir>
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ghclient import DISPLAY_NAME, __version__  # noqa: E402
from ghclient.tray import make_icon  # noqa: E402


def main() -> None:
    build = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "packaging" / "build")
    build.mkdir(parents=True, exist_ok=True)

    # Multi-resolution icon, drawn natively at 256 px (same mark as the tray icon).
    make_icon(256).save(build / "app.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    parts = [int(p) for p in re.findall(r"\d+", __version__)[:3]]
    nums = tuple(parts + [0] * (4 - len(parts)))
    version = ".".join(map(str, nums))
    (build / "version_info.txt").write_text(f"""VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}, mask=0x3f, flags=0x0, OS=0x40004, fileType=0x1, subtype=0x0, date=(0, 0)),
  kids=[
    StringFileInfo([StringTable('040904B0', [
      StringStruct('FileDescription', {DISPLAY_NAME!r}),
      StringStruct('FileVersion', {version!r}),
      StringStruct('InternalName', 'HomeClient'),
      StringStruct('OriginalFilename', 'HomeClient.exe'),
      StringStruct('ProductName', {DISPLAY_NAME!r}),
      StringStruct('ProductVersion', {version!r})])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
""", encoding="utf-8")
    print(f"icon + version info ready ({version})")


if __name__ == "__main__":
    main()

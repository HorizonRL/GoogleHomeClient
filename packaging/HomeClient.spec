# PyInstaller spec: builds dist/HomeClient/ (one-folder, windowed). Run via packaging/build.ps1.
# One-folder (not one-file) on purpose: starts much faster and avoids antivirus false positives.
from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

ROOT = Path(SPECPATH).parent
BUILD = ROOT / "packaging" / "build"

hidden = (
    collect_submodules("uvicorn")
    + collect_submodules("zeroconf")
    + collect_submodules("pychromecast")
    + collect_submodules("google.assistant")
    + ["pystray._win32", "gassist_text"]
)

a = Analysis(
    [str(ROOT / "run.pyw")],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / "ghclient" / "web"), "ghclient/web")] + collect_data_files("certifi"),
    hiddenimports=hidden,
    excludes=["tkinter", "matplotlib", "numpy", "pytest", "IPython"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="HomeClient",
    console=False,
    icon=str(BUILD / "app.ico"),
    version=str(BUILD / "version_info.txt"),
    upx=False,  # UPX-packed binaries trigger antivirus false positives
)
coll = COLLECT(exe, a.binaries, a.datas, name="HomeClient", upx=False)

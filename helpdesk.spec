# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules


project_root = Path(SPECPATH)
datas = [
    (str(project_root / "helpdesk" / "tickets" / "templates"), "tickets/templates"),
    (str(project_root / "helpdesk" / "tickets" / "static"), "tickets/static"),
    (str(project_root / "helpdesk" / "db.sqlite3"), "data"),
]
hiddenimports = (
    collect_submodules("config")
    + collect_submodules("tickets")
    + collect_submodules("django.contrib.admin")
    + collect_submodules("django.contrib.auth")
    + collect_submodules("django.contrib.contenttypes")
    + collect_submodules("django.contrib.sessions")
    + collect_submodules("django.contrib.messages")
    + collect_submodules("django.contrib.staticfiles")
)


a = Analysis(
    [str(project_root / "helpdesk" / "launcher.py")],
    pathex=[str(project_root / "helpdesk")],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="CareDesk",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

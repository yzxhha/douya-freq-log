# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 配置：构建无控制台的 Windows 桌面程序。"""

from pathlib import Path

project_root = Path(SPECPATH).resolve().parents[1]
main_script = project_root / "源代码" / "主程序" / "main.py"

a = Analysis(
    [str(main_script)],
    pathex=[str(main_script.parent)],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="DouyaFreqLog",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
)

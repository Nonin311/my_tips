# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['my_tips.py'],
    pathex=[],
    binaries=[],
    datas=[('app.ico', '.'), ('quotes.txt', '.')],
    hiddenimports=[],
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
    name='my_tips',
    debug=False,
    icon='app.ico',
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='C:\\Users\\31844\\AppData\\Local\\Temp\\16e064c6-db41-48d4-bd40-ccf116e85a51',
)

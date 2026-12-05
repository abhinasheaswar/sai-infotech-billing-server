# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['installer_setup.py'],
    pathex=[],
    binaries=[],
    datas=[('dist/SAI_INFOTECH_Billing.exe', 'payload'), ('assets/sai_infotech_logo.ico', 'assets'), ('assets/installer_logo.png', 'assets')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['PIL', 'reportlab', 'psycopg'],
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
    name='SAI_INFOTECH_Billing_v14_Setup',
    debug=False,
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
    icon=['assets/sai_infotech_logo.ico'],
)

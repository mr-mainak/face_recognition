# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['face_rec_dynamic.py'],
    pathex=[],
    binaries=[],
    datas=[('/home/robo/fr_env/lib/python3.10/site-packages/face_recognition_models/models', 'face_recognition_models/models'), ('utils.py', '.')],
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
    name='face_rec_dynamic',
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

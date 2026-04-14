# -*- mode: python ; coding: utf-8 -*-
'''PyInstaller spec for qr-decode — one-dir cross-platform build.

Run from repo root:
    pyinstaller packaging/qr-decode.spec --noconfirm --clean
Output: dist/qr-decode/  (directory — no temp-dir extraction, fast CLI startup)
'''
from PyInstaller.utils.hooks import collect_all, collect_dynamic_libs

# Gather pyzbar binaries (ships zbar DLLs on Windows; needs system lib on POSIX)
pyzbar_datas, pyzbar_binaries, pyzbar_hidden = collect_all('pyzbar')

# Gather pylibdmtx binaries
dmtx_datas, dmtx_binaries, dmtx_hidden = collect_all('pylibdmtx')

a = Analysis(
    ['entrypoint.py'],
    pathex=[],
    binaries=pyzbar_binaries + dmtx_binaries,
    datas=pyzbar_datas + dmtx_datas,
    hiddenimports=(
        pyzbar_hidden
        + dmtx_hidden
        + [
            'qr2s',
            'qr2s.cli',
            'qr2s.config',
            'qr2s.constants',
            'qr2s.exceptions',
            'qr2s.formatters',
            'qr2s.page_range',
            'qr2s.models',
            'qr2s.parsers',
            'qr2s.processors',
        ]
    ),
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
    [],
    name='qr-decode',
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

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='qr-decode',
)

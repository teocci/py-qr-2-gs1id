# -*- mode: python ; coding: utf-8 -*-
'''PyInstaller spec for qr-decode — one-dir cross-platform build.

Run from repo root:
    pyinstaller packaging/qr-decode.spec --noconfirm --clean
Output: dist/qr-decode/  (directory — no temp-dir extraction, fast CLI startup)
'''
import sys
from PyInstaller.utils.hooks import collect_submodules, collect_dynamic_libs

# Hidden imports — pyzbar and pylibdmtx use ctypes at runtime; PyInstaller
# static analysis misses them.
pyzbar_hidden = collect_submodules('pyzbar')
dmtx_hidden = collect_submodules('pylibdmtx')

# Native DLLs are only bundled inside the Python package on Windows.
# On macOS/Linux, libzbar and libdmtx are installed as system libraries and
# are found by ctypes at runtime without being bundled in the dist directory.
extra_binaries = []
if sys.platform == 'win32':
    extra_binaries += collect_dynamic_libs('pyzbar')
    extra_binaries += collect_dynamic_libs('pylibdmtx')

a = Analysis(
    ['entrypoint.py'],
    pathex=[],
    binaries=extra_binaries,
    datas=[],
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
    exclude_binaries=True,  # required for onedir mode — binaries go to COLLECT, not EXE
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
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='qr-decode',
)

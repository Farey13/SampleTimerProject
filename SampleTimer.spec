# -*- mode: python ; coding: utf-8 -*-

# This is a PyInstaller spec file.
# To build the application, open a terminal in your project's root directory and run:
# pyinstaller SampleTimer.spec --clean

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# This is the more robust way to collect all necessary files for PyQt5
datas = collect_data_files('PyQt5')
hiddenimports = collect_submodules('PyQt5')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas + [
        ('sounds', 'sounds'),
        ('assets', 'assets')
    ], # Combine PyQt5 data with your assets
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SampleTimer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False, # Disabling UPX can improve stability and avoid antivirus flags
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets\\icon.ico',
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False, # Also disable UPX here for consistency
    upx_exclude=[],
    name='SampleTimerApp',
)

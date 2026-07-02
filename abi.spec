# AbiLang — PyInstaller spec file
# Produces a single abi.exe that bundles Python + AbiLang.
#
# Build with:
#   pyinstaller abi.spec
#
# Output: dist/abi.exe  (or dist/abi on Linux/macOS)

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('examples', 'examples'),   # bundle example files inside the exe
    ],
    hiddenimports=[],
    hookspath=[],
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
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='abi',          # output binary name → abi.exe on Windows
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,            # compress with UPX if available
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,        # keep as a console application
    icon=None,           # set to 'assets/icon.ico' if you add one
)

# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['pdf_app.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('app_icon.ico', '.'),
        ('logo_transparent.png', '.'),
        ('logo.png', '.')
    ],
    hiddenimports=[
        'pypdf', 'fitz', 'PIL', 'PIL.Image', 'PIL.ImageOps',
        'PyQt6.QtPrintSupport', 'PyQt6.QtNetwork', 'PyQt6.QtSvg', 'docx', 'openpyxl', 'pdf2docx', 'register_pdf_app'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'torch', 'torchvision', 'torchaudio', 'scipy', 'pandas',
        'matplotlib', 'numba', 'llvmlite', 'pytest', 'IPython',
        'sympy', 'sklearn', 'PIL.SpiderImagePlugin',
        'tkinter', '_tkinter', 'tcl', 'tk', 'unittest', 'pydoc', 'xmlrpc'
    ],
    noarchive=False,
    optimize=0,
)
# Strip unused OpenCV FFmpeg video codec DLLs (pdf2docx only uses image/contour ops)
a.binaries = [b for b in a.binaries if 'opencv_videoio_ffmpeg' not in b[0].lower()]
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PDF_Studyo',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['app_icon.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='PDF_Studyo',
)

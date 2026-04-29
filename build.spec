# -*- mode: python ; coding: utf-8 -*-
"""
Screen2Excel — PyInstaller Build Spec
Builds a one-folder distributable with all OCR models and assets bundled.
"""

import os
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_submodules

block_cipher = None

# Collect EasyOCR data files (models, config)
easyocr_datas = collect_data_files('easyocr')
easyocr_hiddenimports = collect_submodules('easyocr')

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets', 'assets'),
        *easyocr_datas,
    ],
    hiddenimports=[
        'easyocr',
        'torch',
        'torchvision',
        'PIL',
        'cv2',
        'pandas',
        'openpyxl',
        'numpy',
        'beautifulsoup4',
        'bs4',
        'lxml',
        'lxml.etree',
        'scipy',
        'scikit-image',
        'skimage',
        *easyocr_hiddenimports,
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'paddleocr',
        'paddlepaddle',
        'paddle',
        'paddlex',
        'matplotlib',
        'tkinter',
        'IPython',
        'jupyter',
        'notebook',
    ],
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
    name='Screen2Excel',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Windowed app, no console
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
    name='Screen2Excel',
)

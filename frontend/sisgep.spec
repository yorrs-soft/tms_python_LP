# -*- mode: python ; coding: utf-8 -*-
import os
import sys
from PyQt5.QtCore import QLibraryInfo 


block_cipher = None

# --- Obtener ruta de plugins de Qt (automática) ---
qt_plugins = QLibraryInfo.location(QLibraryInfo.PluginsPath)

a = Analysis(
    ['sisgep.py'],
    # pathex=['C:/Users/FACTURACION3/Desktop/Gestion-Soft-Paucars'],
    pathex=[],

    
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)


a.datas += [
            ("UI", "UI/", "DATA"),
            ("resources",  "resources/", "DATA"),
            ("file_reports", "file_reports/", "DATA"),
            ("logos", "logos/", "DATA"),
            ("Fuentes", "Fuentes/", "DATA")
            ]
            

# --- AÑADIR PLUGINS DE QT (clave para el teclado) ---
a.datas += [
    # Carpeta platforms (necesaria para que la app arranque en Windows)
    (os.path.join('platforms', 'qwindows.dll'),
     os.path.join(qt_plugins, 'platforms', 'qwindows.dll'),
     'DATA'),
    # Carpeta platforminputcontexts (la que maneja teclados internacionales)
    (os.path.join('platforminputcontexts', 'qwindowsinputcontext.dll'),
     os.path.join(qt_plugins, 'platforminputcontexts', 'qwindowsinputcontext.dll'),
     'DATA'),
]


pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='sisgep',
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
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='sisgep',
)

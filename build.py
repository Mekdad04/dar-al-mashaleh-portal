"""
Build script to create standalone executable using PyInstaller.
Run this script to compile the Flet app into a portable .exe file.
"""

import PyInstaller.__main__
import os
import shutil

# Clean previous builds
if os.path.exists('build'):
    shutil.rmtree('build')
if os.path.exists('dist'):
    shutil.rmtree('dist')

# PyInstaller options for Flet app
options = [
    'main.py',
    '--name=DarAlMashalehPortal',
    '--onefile',
    '--windowed',
    '--add-data=assets;assets',
    '--add-data=data;data',
    '--hidden-import=flet',
    '--hidden-import=flet_core',
    '--hidden-import=flet_runtime',
    '--hidden-import=flet_view',
    '--collect-all=flet',
    '--collect-all=flet_core',
    '--collect-all=flet_runtime',
    '--collect-all=flet_view',
]

# Add icon if it exists
if os.path.exists('assets/icon.ico'):
    options.append('--icon=assets/icon.ico')

PyInstaller.__main__.run(options)

print("\nBuild complete! Executable is in the 'dist' folder.")
print("Copy the entire 'dist' folder to your USB drive.")

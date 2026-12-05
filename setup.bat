@echo off
REM Treasure Island 3D — one-click setup for Windows.
REM Run this once after cloning the repo. It:
REM   1) restores freeglut.dll next to main.py (needed to open
REM      the game window on Windows),
REM   2) installs PyOpenGL + numpy (minimal requirements),
REM   3) starts the game.
REM Needs Python 3.10+ installed with "Add python.exe to PATH"
REM checked during the Python install.
certutil -decode freeglut.dll.b64 freeglut.dll >nul
py -m pip install --no-cache-dir -r requirements-minimal.txt
py main.py
pause

#!/bin/bash
# Run on Linux / macOS.  On Windows use run.bat instead.
# Needs FreeGLUT:  sudo apt install freeglut3-dev   (Ubuntu/Debian)
set -e
cd "$(dirname "$0")"
if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt
.venv/bin/python test_game.py
.venv/bin/python main.py "$@"

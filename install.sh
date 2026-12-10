#!/usr/bin/env bash
# One-time setup for the background sound extractor.
# Creates a local virtual environment so nothing touches system Python.
set -e

echo "==> Checking system packages"
MISSING=""
command -v ffmpeg >/dev/null || MISSING="$MISSING ffmpeg"
python3 -c "import tkinter" 2>/dev/null || MISSING="$MISSING python3-tk"
python3 -c "import venv"    2>/dev/null || MISSING="$MISSING python3-venv"

if [ -n "$MISSING" ]; then
  echo "Missing:$MISSING"
  echo
  echo "Install them first, then run this again:"
  echo "  Ubuntu/Debian : sudo apt install$MISSING"
  echo "  macOS         : brew install ffmpeg      (tkinter ships with python)"
  exit 1
fi
echo "    all present"

echo "==> Creating virtual environment (.venv)"
[ -d .venv ] || python3 -m venv .venv

echo "==> Installing Python packages"
echo "    this downloads PyTorch and is large (~2 GB) - give it a few minutes"
./.venv/bin/pip install --upgrade pip -q
./.venv/bin/pip install -r requirements.txt

cat <<'MSG'

Done.

Start the desktop app:
    ./.venv/bin/python app.py

Or the command line:
    ./.venv/bin/python cli.py "https://youtube.com/watch?v=..."
MSG

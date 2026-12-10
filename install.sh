#!/usr/bin/env bash
# One-time setup for the background sound extractor.
set -e
echo "==> Checking ffmpeg"
command -v ffmpeg >/dev/null || {
  echo "ffmpeg is missing. Install it first:"
  echo "  Ubuntu/Debian : sudo apt install ffmpeg"
  echo "  macOS         : brew install ffmpeg"
  exit 1
}
echo "==> Installing Python packages"
pip install -r requirements.txt
echo
echo "Done. Start the app with:   python app.py"

#!/usr/bin/env python3
"""Split a video link, video file, or audio file into vocals and background (no-vocal) tracks.

Usage:
  python separate_audio.py "https://www.youtube.com/watch?v=XXXXXXXX"
  python separate_audio.py myclip.mp4
  python separate_audio.py song.mp3

Output goes to ./separated/ as MP3 files:
  <name>_vocals.mp3     the voice
  <name>_no_vocals.mp3  the background sound / music

Requirements:
  pip install yt-dlp demucs
  ffmpeg installed and on PATH (https://ffmpeg.org/download.html)
"""
import shutil
import subprocess
import sys
from pathlib import Path

OUT = Path("separated")
WORK = OUT / "_work"


def run(cmd):
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True)


def get_source(arg: str) -> Path:
    """Return a WAV file path for a URL or a local media file."""
    WORK.mkdir(parents=True, exist_ok=True)
    wav = WORK / "source.wav"
    if arg.startswith(("http://", "https://")):
        # Download the audio track of the link and convert it to WAV.
        run([sys.executable, "-m", "yt_dlp", "-x", "--audio-format", "wav",
             "-o", str(WORK / "source.%(ext)s"), arg])
    else:
        src = Path(arg)
        if not src.exists():
            sys.exit(f"File not found: {src}")
        # Works for mp4/mkv/mov (takes the audio) and mp3/wav/m4a alike.
        run(["ffmpeg", "-y", "-i", str(src), "-vn", "-ac", "2", "-ar", "44100", str(wav)])
    return wav


def separate(wav: Path, name: str):
    """Split the WAV into vocals and everything-else using Demucs (two stems)."""
    run([sys.executable, "-m", "demucs", "--two-stems", "vocals",
         "-n", "htdemucs", "-o", str(WORK), str(wav)])
    stem_dir = WORK / "htdemucs" / wav.stem
    for stem in ("vocals", "no_vocals"):
        src = stem_dir / f"{stem}.wav"
        dst = OUT / f"{name}_{stem}.mp3"
        run(["ffmpeg", "-y", "-i", str(src), "-codec:a", "libmp3lame", "-q:a", "2", str(dst)])
        print("Saved:", dst)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    arg = sys.argv[1]
    OUT.mkdir(exist_ok=True)
    wav = get_source(arg)
    name = "link_track" if arg.startswith(("http://", "https://")) else Path(arg).stem
    separate(wav, name)
    shutil.rmtree(WORK, ignore_errors=True)
    print("Done. Check the 'separated' folder.")


if __name__ == "__main__":
    main()

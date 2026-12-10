# Background Sound Extractor

Pull the background music out of any video or song, and get the vocals as a separate file.

Paste a video link, or pick an MP3 or video from your computer. You get back two files:

| File | What's in it |
|---|---|
| `<name>_no_vocals.mp3` | the background sound and music |
| `<name>_vocals.mp3` | the voice on its own |

Built because finding a clean copy of a background track you heard in a video is usually
impossible — this separates it out of the video itself.

## How it works

The audio is pulled from the link or file with **yt-dlp** and **ffmpeg**, then split by
**[Demucs](https://github.com/adefossez/demucs)**, an open-source source-separation model
from Meta Research. Everything runs on your own machine; nothing is uploaded anywhere.

## Install

You need **Python 3.9+** and **ffmpeg**.

```bash
# ffmpeg
sudo apt install ffmpeg        # Ubuntu / Debian
brew install ffmpeg            # macOS

# the rest
git clone git@github.com:irfanhsajid/bg-sound-extractor.git
cd bg-sound-extractor
bash install.sh
```

## Use

**Desktop app** — a window with a link box and a file picker:

```bash
./.venv/bin/python app.py
```

Results are saved to `~/Separated`, and the *Open output folder* button takes you there.

**Command line** — same thing, one item at a time:

```bash
./.venv/bin/python cli.py "https://www.youtube.com/watch?v=XXXXXXXX"
./.venv/bin/python cli.py myclip.mp4
./.venv/bin/python cli.py song.mp3
```

Results land in `./separated`.

## Notes

- The first run downloads the Demucs model (roughly 300 MB). It's cached after that.
- Separation is slow on a CPU — a few minutes for a typical song. An NVIDIA GPU is much faster.
- Demucs is trained on music, so it does best on music beds. Pure ambient or sound-effect
  beds come out usable but not perfect.
- Long videos are processed whole. Trim first with ffmpeg if you only want a section:
  ```bash
  ffmpeg -ss 00:01:30 -t 00:00:30 -i input.mp4 clip.mp4
  ```

## A word on using what comes out

Separating audio doesn't change who owns it. A background track lifted from someone's video
is still their track, and putting it in your own reel or ad usually needs a licence or
permission. For music you can reuse freely, look at the YouTube Audio Library, Pixabay Music,
or Free Music Archive. Downloading from some sites also goes against their terms of service —
worth checking before you do.

This tool is for separating audio you already have the right to use.

## Licence

MIT — see [LICENSE](LICENSE).

#!/usr/bin/env python3
"""Vocal & Background Splitter - desktop app (Tkinter).

Paste a video link (YouTube etc.) or pick a local mp3 / video file.
Saves two MP3 files per item into ~/Separated:
  <name>_vocals.mp3      the voice only
  <name>_no_vocals.mp3   the background sound / music

Run with the project's virtual environment:
    ./.venv/bin/python app.py
"""
import importlib.util
import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

OUT = Path.home() / "Separated"
MEDIA_TYPES = [("Audio/Video", "*.mp3 *.wav *.m4a *.flac *.mp4 *.mkv *.mov *.webm"),
               ("All files", "*.*")]
# The interpreter running this script - i.e. the one inside .venv, which is
# where yt-dlp and demucs actually live. Calling them as bare commands would
# look on the system PATH instead and fail.
PYTHON = sys.executable
NO_WINDOW = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0


def run(cmd):
    """Run a command; raise with the tail of its error output if it fails."""
    res = subprocess.run(cmd, capture_output=True, text=True, creationflags=NO_WINDOW)
    if res.returncode != 0:
        raise RuntimeError((res.stderr or res.stdout)[-800:])


def pipeline(arg, is_url, log, segment=None):
    work = OUT / "_work"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    wav = work / "source.wav"

    if is_url:
        log("Downloading audio from the link...")
        run([PYTHON, "-m", "yt_dlp", "-x", "--audio-format", "wav",
             "-o", str(work / "source.%(ext)s"), arg])
        name = "link_track"
    else:
        log("Reading the file...")
        run(["ffmpeg", "-y", "-i", arg, "-vn", "-ac", "2", "-ar", "44100", str(wav)])
        name = Path(arg).stem

    log("Separating vocals (first run downloads the model, ~300 MB)...")
    cmd = [PYTHON, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs"]
    if segment:
        cmd += ["--segment", str(segment)]
    cmd += ["-o", str(work), str(wav)]
    run(cmd)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    stem_dir = work / "htdemucs" / "source"
    for stem in ("vocals", "no_vocals"):
        dst = OUT / f"{name}_{stamp}_{stem}.mp3"
        run(["ffmpeg", "-y", "-i", str(stem_dir / f"{stem}.wav"),
             "-codec:a", "libmp3lame", "-q:a", "2", str(dst)])
        log(f"Saved: {dst.name}")

    shutil.rmtree(work, ignore_errors=True)


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Vocal & Background Splitter")
        self.root.geometry("660x420")
        self.q = queue.Queue()
        self.busy = False

        frm = ttk.Frame(root, padding=14)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text="Paste a video link:").pack(anchor="w")
        self.url_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.url_var).pack(fill="x", pady=(2, 8))

        row = ttk.Frame(frm)
        row.pack(fill="x")
        self.link_btn = ttk.Button(row, text="Split link", command=self.split_link)
        self.link_btn.pack(side="left")
        self.file_btn = ttk.Button(row, text="Pick file (mp3 / video)...", command=self.split_file)
        self.file_btn.pack(side="left", padx=8)
        ttk.Button(row, text="Open output folder", command=self.open_out).pack(side="right")

        # Low-memory mode: smaller chunks use less RAM on long files.
        opt = ttk.Frame(frm)
        opt.pack(fill="x", pady=(8, 0))
        self.low_mem = tk.BooleanVar(value=False)
        ttk.Checkbutton(opt, text="Low memory mode (slower, for long videos)",
                        variable=self.low_mem).pack(side="left")

        self.text = tk.Text(frm, height=12, state="disabled", wrap="word")
        self.text.pack(fill="both", expand=True, pady=(10, 0))
        self.bar = ttk.Progressbar(frm, mode="indeterminate")
        self.bar.pack(fill="x", pady=(8, 0))

        self.write(f"Ready. Files will be saved to: {OUT}")
        self.check_deps()
        self.root.after(100, self.drain)

    def check_deps(self):
        """Warn up front about anything missing, rather than mid-job."""
        if shutil.which("ffmpeg") is None:
            self.write("WARNING: 'ffmpeg' not found. Install it: sudo apt install ffmpeg")
        for mod, name in (("yt_dlp", "yt-dlp"), ("demucs", "demucs")):
            if importlib.util.find_spec(mod) is None:
                self.write(f"WARNING: '{name}' is not installed in this environment.")
                self.write("         Run: bash install.sh   then start with ./.venv/bin/python app.py")

    def write(self, msg):
        self.text.configure(state="normal")
        self.text.insert("end", msg + "\n")
        self.text.see("end")
        self.text.configure(state="disabled")

    def split_link(self):
        url = self.url_var.get().strip()
        if not url.startswith(("http://", "https://")):
            messagebox.showwarning("Link needed", "Paste a full link starting with https://")
            return
        self.start(url, True)

    def split_file(self):
        path = filedialog.askopenfilename(filetypes=MEDIA_TYPES)
        if path:
            self.start(path, False)

    def start(self, arg, is_url):
        if self.busy:
            messagebox.showinfo("Busy", "Please wait for the current job to finish.")
            return
        self.busy = True
        self.link_btn.configure(state="disabled")
        self.file_btn.configure(state="disabled")
        self.bar.start(12)
        OUT.mkdir(parents=True, exist_ok=True)
        self.write(f"--- Starting: {arg}")
        seg = 7 if self.low_mem.get() else None
        threading.Thread(target=self.worker, args=(arg, is_url, seg), daemon=True).start()

    def worker(self, arg, is_url, seg):
        try:
            pipeline(arg, is_url, lambda m: self.q.put(("log", m)), segment=seg)
            self.q.put(("log", "Done."))
        except Exception as e:  # show any failure in the window
            self.q.put(("log", f"ERROR: {e}"))
        finally:
            self.q.put(("idle", None))

    def drain(self):
        try:
            while True:
                kind, msg = self.q.get_nowait()
                if kind == "log":
                    self.write(msg)
                elif kind == "idle":
                    self.busy = False
                    self.bar.stop()
                    self.link_btn.configure(state="normal")
                    self.file_btn.configure(state="normal")
        except queue.Empty:
            pass
        self.root.after(100, self.drain)

    def open_out(self):
        OUT.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            os.startfile(OUT)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(OUT)])
        else:
            subprocess.Popen(["xdg-open", str(OUT)])


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()

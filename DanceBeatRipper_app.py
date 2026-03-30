import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys
import yt_dlp


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and PyInstaller."""
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class YoutubeAudioRipper:
    def __init__(self, root):
        self.root = root
        self.root.title("Dance Beat Ripper")
        self.root.geometry("620x600")
        self.root.resizable(False, False)
        self.root.configure(bg="#0f0f0f")

        self.output_dir = os.path.expanduser("~/Music")
        os.makedirs(self.output_dir, exist_ok=True)

        self._build_ui()

    def _build_ui(self):
        # ── Title bar ──────────────────────────────────────────────
        header = tk.Frame(self.root, bg="#0f0f0f")
        header.pack(fill="x", pady=(28, 0), padx=30)

        tk.Label(
            header,
            text="🎵 Dance Beat Ripper",
            font=("Georgia", 22, "bold"),
            fg="#f5c842",
            bg="#0f0f0f",
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Extract audio from YouTube videos for dance class",
            font=("Helvetica", 10),
            fg="#888888",
            bg="#0f0f0f",
        ).pack(anchor="w", pady=(2, 0))

        # Divider
        tk.Frame(self.root, bg="#2a2a2a", height=1).pack(fill="x", padx=30, pady=18)

        # ── URL input ─────────────────────────────────────────────
        body = tk.Frame(self.root, bg="#0f0f0f")
        body.pack(fill="x", padx=30)

        tk.Label(body, text="YouTube URL", font=("Helvetica", 10, "bold"),
                 fg="#cccccc", bg="#0f0f0f").pack(anchor="w")

        url_row = tk.Frame(body, bg="#0f0f0f")
        url_row.pack(fill="x", pady=(6, 0))

        self.url_var = tk.StringVar()
        url_entry = tk.Entry(
            url_row,
            textvariable=self.url_var,
            font=("Courier", 11),
            bg="#1e1e1e",
            fg="#ffffff",
            insertbackground="#f5c842",
            relief="flat",
            bd=0,
        )
        url_entry.pack(fill="x", ipady=10, padx=(0, 0))
        url_entry.configure(highlightthickness=1, highlightcolor="#f5c842",
                            highlightbackground="#333333")

        # Paste button
        tk.Button(
            body,
            text="⎘ Paste from clipboard",
            font=("Helvetica", 9),
            fg="#888888",
            bg="#0f0f0f",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self._paste_url,
            activebackground="#0f0f0f",
            activeforeground="#f5c842",
        ).pack(anchor="e", pady=(4, 0))

        # ── Format selector ───────────────────────────────────────
        tk.Label(body, text="Audio Format", font=("Helvetica", 10, "bold"),
                 fg="#cccccc", bg="#0f0f0f").pack(anchor="w", pady=(16, 6))

        fmt_row = tk.Frame(body, bg="#0f0f0f")
        fmt_row.pack(fill="x")

        self.format_var = tk.StringVar(value="mp3")
        for fmt in ["mp3", "m4a", "wav", "ogg"]:
            rb = tk.Radiobutton(
                fmt_row,
                text=fmt.upper(),
                variable=self.format_var,
                value=fmt,
                font=("Helvetica", 10),
                fg="#cccccc",
                bg="#1e1e1e",
                selectcolor="#2e2e2e",
                activebackground="#1e1e1e",
                activeforeground="#f5c842",
                relief="flat",
                padx=10,
                pady=6,
                cursor="hand2",
            )
            rb.pack(side="left", padx=(0, 8))

        # ── Output folder ─────────────────────────────────────────
        tk.Label(body, text="Save To", font=("Helvetica", 10, "bold"),
                 fg="#cccccc", bg="#0f0f0f").pack(anchor="w", pady=(16, 6))

        dir_row = tk.Frame(body, bg="#0f0f0f")
        dir_row.pack(fill="x")

        self.dir_label = tk.Label(
            dir_row,
            text=self.output_dir,
            font=("Courier", 9),
            fg="#888888",
            bg="#1e1e1e",
            anchor="w",
        )
        self.dir_label.pack(side="left", fill="x", expand=True, ipady=8, padx=8)

        tk.Button(
            dir_row,
            text="Browse",
            font=("Helvetica", 9, "bold"),
            fg="#0f0f0f",
            bg="#f5c842",
            relief="flat",
            bd=0,
            padx=14,
            cursor="hand2",
            command=self._browse_dir,
            activebackground="#e0b430",
            activeforeground="#0f0f0f",
        ).pack(side="right", padx=(8, 0), ipady=6)

        # ── Download button ───────────────────────────────────────
        tk.Frame(self.root, bg="#0f0f0f").pack(pady=6)

        self.dl_btn = tk.Button(
            self.root,
            text="⬇  Extract Audio",
            font=("Helvetica", 13, "bold"),
            fg="#0f0f0f",
            bg="#f5c842",
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self._start_download,
            activebackground="#e0b430",
            activeforeground="#0f0f0f",
        )
        self.dl_btn.pack(fill="x", padx=30, ipady=12, pady=(8, 0))

        # ── Progress bar ──────────────────────────────────────────
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            self.root,
            variable=self.progress_var,
            maximum=100,
            mode="determinate",
        )
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("yellow.Horizontal.TProgressbar",
                        troughcolor="#1e1e1e", background="#f5c842",
                        bordercolor="#0f0f0f", lightcolor="#f5c842",
                        darkcolor="#f5c842")
        self.progress_bar.configure(style="yellow.Horizontal.TProgressbar")
        self.progress_bar.pack(fill="x", padx=30, pady=(10, 0))

        # ── Status label ──────────────────────────────────────────
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Helvetica", 9),
            fg="#888888",
            bg="#0f0f0f",
            wraplength=560,
            justify="left",
        )
        self.status_label.pack(anchor="w", padx=30, pady=(8, 0))

    # ── Actions ────────────────────────────────────────────────────

    def _paste_url(self):
        try:
            text = self.root.clipboard_get()
            self.url_var.set(text.strip())
        except Exception:
            pass

    def _browse_dir(self):
        folder = filedialog.askdirectory(initialdir=self.output_dir)
        if folder:
            self.output_dir = folder
            self.dir_label.config(text=folder)

    def _start_download(self):
        url = self.url_var.get().strip()
        if not url:
            messagebox.showwarning("No URL", "Please paste a YouTube URL first.")
            return

        self.dl_btn.config(state="disabled", text="Extracting…")
        self.progress_var.set(0)
        self._set_status("Starting download…", "#888888")

        thread = threading.Thread(target=self._download, args=(url,), daemon=True)
        thread.start()

    def _download(self, url):
        audio_format = self.format_var.get()

        def progress_hook(d):
            if d["status"] == "downloading":
                pct = d.get("_percent_str", "0%").strip().replace("%", "")
                try:
                    self.progress_var.set(float(pct))
                    self._set_status(
                        f"Downloading… {d.get('_percent_str','').strip()}  "
                        f"({d.get('_speed_str','').strip()})", "#f5c842"
                    )
                except ValueError:
                    pass
            elif d["status"] == "finished":
                self._set_status("Converting to audio…", "#f5c842")
                self.progress_var.set(95)

        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": os.path.join(self.output_dir, "%(title)s.%(ext)s"),
            "ffmpeg_location": r"C:\ffmpeg\bin",
            "extractor_args": {"youtube": {"player_client": ["tv_embedded"]}},
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": audio_format,
                    "preferredquality": "192",
                }
            ],
            "progress_hooks": [progress_hook],
            "quiet": True,
            "no_warnings": False,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title", "Unknown")

            self.progress_var.set(100)
            self._set_status(
                f"✅  Saved: {title}.{audio_format}  →  {self.output_dir}", "#4caf82"
            )

        except yt_dlp.utils.DownloadError as e:
            err = str(e)
            if any(k in err.lower() for k in
                   ["copyright", "not available", "private", "members only",
                    "sign in", "restricted", "not permitted", "drm"]):
                self._set_status(
                    "⛔  This video does not allow audio extraction "
                    "(it may be private, region-locked, members-only, or copyright-protected).",
                    "#e05c5c",
                )
            else:
                self._set_status(f"❌  Error: {err[:200]}", "#e05c5c")
            self.progress_var.set(0)

        except Exception as e:
            self._set_status(f"❌  Unexpected error: {str(e)[:200]}", "#e05c5c")
            self.progress_var.set(0)

        finally:
            self.root.after(0, lambda: self.dl_btn.config(
                state="normal", text="⬇  Extract Audio"))

    def _set_status(self, msg, color="#888888"):
        self.root.after(0, lambda: (
            self.status_var.set(msg),
            self.status_label.config(fg=color),
        ))


def main():
    root = tk.Tk()
    app = YoutubeAudioRipper(root)
    root.mainloop()


if __name__ == "__main__":
    main()

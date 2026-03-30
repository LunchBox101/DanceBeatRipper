# 🎵 Dance Beat Ripper

A simple desktop app for extracting audio from YouTube videos. Built for dance instructors who want to pull music from YouTube for class use.

---

## Features

- Paste any YouTube URL and extract the audio
- Choose output format: **MP3, M4A, WAV, OGG**
- Browse to pick your save location
- Live progress bar and download speed indicator
- Clear error messages when a video is restricted, private, or copyright-blocked

---

## Requirements

Before running the app, make sure you have the following installed:

### 1. Python 3.10+
Download from [python.org](https://www.python.org/downloads/)
> ⚠️ During install, check **"Add Python to PATH"**

### 2. ffmpeg
Download from [gyan.dev/ffmpeg/builds](https://www.gyan.dev/ffmpeg/builds/) — grab `ffmpeg-release-essentials.zip`

Extract it and move the `bin` folder somewhere permanent, e.g. `C:\ffmpeg\bin`, then add that path to your **System Environment Variables → Path**.

Verify it works:
```
ffmpeg -version
```

### 3. Node.js
Download the LTS version from [nodejs.org](https://nodejs.org)

Verify it works:
```
node --version
```

### 4. Python dependencies
```
pip install yt-dlp
```

---

## Running the App

```
python DanceBeatRipper_app.py
```

---

## Configuration

If ffmpeg is not being detected automatically, open `DanceBeatRipper_app.py` and find the `ydl_opts` block. Add or update this line with your ffmpeg path:

```python
"ffmpeg_location": r"C:\ffmpeg\bin",
```

---

## Notes

- Some YouTube videos cannot be downloaded due to copyright restrictions, regional blocks, or private/members-only settings. The app will display a clear message when this happens.
- This app is intended for personal, non-commercial use only (e.g. dance instruction).

---

## Built With

- [Python](https://www.python.org/)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [tkinter](https://docs.python.org/3/library/tkinter.html)
- [ffmpeg](https://ffmpeg.org/)

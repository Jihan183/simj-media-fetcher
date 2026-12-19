BY: MUHAMAD JIHAN SAYIDHU ( SJ / SimJ )

# SIMJ Media Fetcher

SIMJ Media Fetcher is a Windows desktop app for finding and downloading YouTube videos, Shorts, and audio. It started as a simple PowerShell + `yt-dlp` command workflow and grew into a `CustomTkinter` desktop app with a Dark/Light Studio UI.

## How This App Was Built (Journey & Updates)
1. **Base Setup:** Installed Python 3.12 via `winget`, then fixed the `yt-dlp` PATH issue by running `python -m pip install -U yt-dlp` and calling `[sys.executable, "-m", "yt_dlp"]` inside the app.
2. **First Desktop App:** Created `yt_downloader_app.py` with `tkinter` and `Start_YT_App.bat` (`pythonw`) for one-click launch.
3. **Hiding the Black CLI Window:** Added `CREATE_NO_WINDOW` and `STARTUPINFO` (`SW_HIDE`) to `subprocess.Popen`, plus `--newline` for clean log lines inside the app.
4. **UI Upgrade (`CustomTkinter`):** Moved to a Dark Studio (`#0F172A` / `#1E293B`) and Light switch interface with `Nirmala UI` and `Cascadia Code` fonts.
5. **Input & Button Polish:** Added leading icons, inline Paste and Clear buttons, focus glow borders (`#3B82F6`), a Save Path + Browse group, an outline Preview button, a primary Download button, ghost utility buttons, and hand cursors.
6. **Icon & Taskbar Fixes:** Converted `SimJ-YTVDO-Downloader-2.ico` into a multi-size `simj_yt.ico` (256px down to 16px), set `AppUserModelID`, and refreshed Windows icon/taskbar caches.
7. **Git & GitHub Ready:** Added `.gitignore` and this `README.md` so you can commit and push cleanly.

## What This App Does
- **Three Input Modes:** Download or search using a direct video/Shorts URL, a video title, or a channel URL plus keywords.
- **Channel Preview:** Lists matching video URLs and titles from a channel's `/videos` page before downloading.
- **Format & Quality Options:** Choose `MP4` (`Best`, `1080p`, `720p`) or `MP3` audio extraction.
- **Clipboard Smart Paste:** Detects channel URLs vs. video URLs/keywords from the clipboard and switches the mode automatically.
- **Live Progress & Controls:** Shows a progress bar, speed, ETA, file size, `Hide Log`, `Clear Log`, `Copy Last Path`, `Open Folder`, and a completion sound.
- **Recent History:** Saves up to 5 recent downloads in `history.json` (ignored by Git) with quick `Play` buttons.
- **No Pop-Up Console:** Runs `yt-dlp` with hidden console flags so logs stay inside the app.

## Project Structure
```text
C:\YT_App\
├── yt_downloader_app.py      # Main CustomTkinter app and yt-dlp runner
├── Start_YT_App.bat          # Launcher using pythonw (no console window)
├── simj_yt.ico               # Multi-size app, shortcut, and taskbar icon
├── Downloads/                # Default output folder (ignored by Git)
├── history.json              # Local recent history (ignored by Git)
├── .gitignore                # Excludes cache, backups, Downloads, history
└── README.md                 # Project guide and documentation


BY: MUHAMAD JIHAN SAYIDHU ( SJ / SimJ )
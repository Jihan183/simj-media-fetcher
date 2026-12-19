import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext

DOWNLOAD_DIR = r"C:\YT_App\Downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

PYTHON_EXE = sys.executable
YT_DLP_CMD = [PYTHON_EXE, "-m", "yt_dlp"]


def run_command(cmd):
    output_box.insert(tk.END, f"\n>>> இயக்கப்படும் கட்டளை:\n{' '.join(cmd)}\n\n")
    output_box.see(tk.END)
    try:
        startupinfo = None
        creationflags = 0
        if os.name == "nt":
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            creationflags = subprocess.CREATE_NO_WINDOW

        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            startupinfo=startupinfo,
            creationflags=creationflags,
        )
        for line in process.stdout:
            output_box.insert(tk.END, line)
            output_box.see(tk.END)
        process.wait()
        if process.returncode == 0:
            output_box.insert(tk.END, "\n✅ பணி வெற்றிகரமாக முடிந்தது!\n")
        else:
            output_box.insert(tk.END, f"\n⚠️ பிழை ஏற்பட்டது (Code: {process.returncode})\n")
    except FileNotFoundError:
        output_box.insert(
            tk.END,
            "\n❌ பிழை: yt-dlp இயக்க முடியவில்லை. 'python -m pip install -U yt-dlp' இயக்கவும்.\n",
        )
    output_box.see(tk.END)


def search_in_channel():
    channel_url = entry_channel.get().strip()
    keyword = entry_query.get().strip()

    if not channel_url or not keyword:
        messagebox.showwarning(
            "தகவல் தேவை",
            "சேனல் URL மற்றும் தேட வேண்டிய Keyword இரண்டையும் உள்ளிடவும்.",
        )
        return

    videos_url = channel_url.rstrip("/") + "/videos"
    cmd = YT_DLP_CMD + [
        "--newline",
        "--flat-playlist",
        "--match-title",
        keyword,
        "--print",
        "%(webpage_url)s | %(title)s",
        videos_url,
    ]
    threading.Thread(target=run_command, args=(cmd,), daemon=True).start()


def download_video():
    query = entry_query.get().strip()
    channel_url = entry_channel.get().strip()
    audio_only = var_audio_only.get()

    if not query:
        messagebox.showwarning("தகவல் தேவை", "Video URL, Title அல்லது Keyword உள்ளிடவும்.")
        return

    out_template = os.path.join(DOWNLOAD_DIR, "%(uploader)s - %(title)s.%(ext)s")

    if audio_only:
        format_args = ["--newline", "-f", "ba", "--extract-audio", "--audio-format", "mp3"]
    else:
        format_args = ["--newline", "-f", "bv*+ba/b", "--merge-output-format", "mp4"]

    if query.startswith("http://") or query.startswith("https://"):
        target = [query]
    elif channel_url:
        videos_url = channel_url.rstrip("/") + "/videos"
        target = [videos_url, "--match-title", query, "--playlist-items", "1"]
    else:
        target = [f"ytsearch1:{query}"]

    cmd = YT_DLP_CMD + format_args + ["-o", out_template] + target
    threading.Thread(target=run_command, args=(cmd,), daemon=True).start()


def open_downloads_folder():
    os.startfile(DOWNLOAD_DIR)


# --- GUI Window அமைப்பு ---
root = tk.Tk()
root.title("YT Video Downloader (PowerShell / yt-dlp Wrapper)")
root.geometry("760x540")
root.configure(padx=15, pady=15)

tk.Label(
    root,
    text="YouTube வீடியோ / ஆடியோ டவுன்லோடர்",
    font=("Arial", 14, "bold"),
).pack(anchor="w", pady=(0, 10))

tk.Label(
    root,
    text="1) Video URL / வீடியோ தலைப்பு (Title) / கீவேர்ட் (Keyword):",
    font=("Arial", 10, "bold"),
).pack(anchor="w")
entry_query = tk.Entry(root, width=90, font=("Arial", 10))
entry_query.pack(fill="x", pady=(2, 10))

tk.Label(
    root,
    text="2) YouTube Channel URL (விரும்பினால் மட்டும் - Channel-க்குள் தேட):",
    font=("Arial", 10),
).pack(anchor="w")
entry_channel = tk.Entry(root, width=90, font=("Arial", 10))
entry_channel.pack(fill="x", pady=(2, 10))

var_audio_only = tk.BooleanVar(value=False)
tk.Checkbutton(
    root,
    text="ஆடியோ மட்டும் டவுன்லோட் செய் (MP3)",
    variable=var_audio_only,
    font=("Arial", 10),
).pack(anchor="w", pady=(0, 10))

btn_frame = tk.Frame(root)
btn_frame.pack(fill="x", pady=(0, 10))

tk.Button(
    btn_frame,
    text="Channel-ல் தேடு (Preview)",
    command=search_in_channel,
    bg="#2563eb",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=12,
    pady=6,
).pack(side="left", padx=(0, 10))

tk.Button(
    btn_frame,
    text="டவுன்லோட் செய் (Download)",
    command=download_video,
    bg="#16a34a",
    fg="white",
    font=("Arial", 10, "bold"),
    padx=12,
    pady=6,
).pack(side="left", padx=(0, 10))

tk.Button(
    btn_frame,
    text="Downloads கோப்புறையைத் திற",
    command=open_downloads_folder,
    font=("Arial", 10),
    padx=10,
    pady=6,
).pack(side="left")

tk.Label(root, text="இயக்க விவரங்கள் (Live Log):", font=("Arial", 10)).pack(anchor="w")
output_box = scrolledtext.ScrolledText(
    root, height=16, font=("Consolas", 9), bg="#111827", fg="#f3f4f6"
)
output_box.pack(fill="both", expand=True, pady=(2, 0))

root.mainloop()
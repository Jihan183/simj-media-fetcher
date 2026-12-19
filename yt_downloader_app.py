import json
import os
import re
import subprocess
import sys
import threading
import winsound
from tkinter import filedialog
import customtkinter as ctk

APP_DIR = r"C:\YT_App"
DEFAULT_DOWNLOAD_DIR = os.path.join(APP_DIR, "Downloads")
HISTORY_FILE = os.path.join(APP_DIR, "history.json")
ICON_PATH = os.path.join(APP_DIR, "simj_yt.ico")

os.makedirs(DEFAULT_DOWNLOAD_DIR, exist_ok=True)
ctk.set_appearance_mode("Dark")

FONT_MAIN = "Nirmala UI"
FONT_MONO = "Cascadia Code"

PALETTES = {
    "dark": {
        "bg": "#0F172A",
        "card": "#1E293B",
        "border": "#334155",
        "focus": "#3B82F6",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "input_bg": "#0F172A",
        "cta": "#EF4444",
        "cta_hover": "#DC2626",
        "outline_fg": "transparent",
        "outline_border": "#3B82F6",
        "outline_hover": "#172554",
        "ghost_hover": "#334155",
        "log_bg": "#0B1120",
        "log_fg": "#E2E8F0",
    },
    "light": {
        "bg": "#F8FAFC",
        "card": "#FFFFFF",
        "border": "#CBD5E1",
        "focus": "#2563EB",
        "text": "#0F172A",
        "muted": "#475569",
        "input_bg": "#F1F5F9",
        "cta": "#DC2626",
        "cta_hover": "#B91C1C",
        "outline_fg": "transparent",
        "outline_border": "#2563EB",
        "outline_hover": "#EFF6FF",
        "ghost_hover": "#E2E8F0",
        "log_bg": "#F1F5F9",
        "log_fg": "#0F172A",
    },
}


class SIMJMediaFetcher(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SIMJ Media Fetcher")
        self.geometry("960x780")
        self.minsize(840, 680)

        if os.path.exists(ICON_PATH):
            try:
                self.iconbitmap(ICON_PATH)
            except Exception:
                pass

        self.theme_mode = "dark"
        self.download_dir = DEFAULT_DOWNLOAD_DIR
        self.last_file_path = ""
        self.log_visible = True
        self.history = self.load_history()

        self.build_ui()
        self.apply_theme()
        self.render_history()

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data[:5] if isinstance(data, list) else []
            except Exception:
                return []
        return []

    def save_history(self, title, filepath):
        entry = {"title": title, "path": filepath}
        self.history = [x for x in self.history if x.get("path") != filepath]
        self.history.insert(0, entry)
        self.history = self.history[:5]
        try:
            with open(HISTORY_FILE, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except Exception:
            pass
        self.render_history()

    def set_hand_cursor(self, *widgets):
        for w in widgets:
            try:
                w.configure(cursor="hand2")
            except Exception:
                pass

    def bind_focus_glow(self, container, entry):
        def on_in(_e):
            p = PALETTES[self.theme_mode]
            container.configure(border_color=p["focus"], border_width=2)

        def on_out(_e):
            p = PALETTES[self.theme_mode]
            container.configure(border_color=p["border"], border_width=1)

        entry.bind("<FocusIn>", on_in)
        entry.bind("<FocusOut>", on_out)

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # Header
        self.header_card = ctk.CTkFrame(self, corner_radius=12, border_width=1)
        self.header_card.grid(row=0, column=0, padx=16, pady=(14, 8), sticky="ew")
        self.header_card.grid_columnconfigure(1, weight=1)

        self.brand_lbl = ctk.CTkLabel(self.header_card, text="▶  SIMJ Media Fetcher", font=(FONT_MAIN, 20, "bold"))
        self.brand_lbl.grid(row=0, column=0, padx=16, pady=12, sticky="w")

        self.status_pill = ctk.CTkLabel(
            self.header_card, text="● Ready", font=(FONT_MAIN, 12, "bold"),
            corner_radius=16, padx=14, pady=5, fg_color="#16A34A", text_color="#FFFFFF"
        )
        self.status_pill.grid(row=0, column=2, padx=(0, 10), pady=12)

        self.theme_btn = ctk.CTkButton(
            self.header_card, text="◐ Theme", width=92, height=34, corner_radius=8,
            font=(FONT_MAIN, 12, "bold"), command=self.toggle_theme
        )
        self.theme_btn.grid(row=0, column=3, padx=(0, 14), pady=12)

        # Input Card (Leading Icons + Inline Paste/Clear + Focus Glow)
        self.input_card = ctk.CTkFrame(self, corner_radius=12, border_width=1)
        self.input_card.grid(row=1, column=0, padx=16, pady=6, sticky="ew")
        self.input_card.grid_columnconfigure(0, weight=1)

        self.mode_seg = ctk.CTkSegmentedButton(
            self.input_card, values=["Direct URL", "Title Search", "Channel + Keyword"],
            corner_radius=8, font=(FONT_MAIN, 12, "bold"), command=self.on_mode_change
        )
        self.mode_seg.set("Direct URL")
        self.mode_seg.grid(row=0, column=0, padx=16, pady=(14, 10), sticky="w")

        # Input Bar 1 (44px)
        self.query_box = ctk.CTkFrame(self.input_card, height=44, corner_radius=8, border_width=1)
        self.query_box.grid(row=1, column=0, padx=16, pady=(0, 10), sticky="ew")
        self.query_box.grid_columnconfigure(1, weight=1)
        self.query_box.grid_propagate(False)

        self.query_icon = ctk.CTkLabel(self.query_box, text="🔗", font=(FONT_MAIN, 15), width=36)
        self.query_icon.grid(row=0, column=0, padx=(6, 2))

        self.entry_query = ctk.CTkEntry(
            self.query_box, border_width=0, fg_color="transparent",
            font=(FONT_MAIN, 13), placeholder_text="Video URL / வீடியோ தலைப்பு / Keyword உள்ளிடவும்..."
        )
        self.entry_query.grid(row=0, column=1, sticky="nsew", padx=(2, 4))

        self.btn_inline_paste = ctk.CTkButton(
            self.query_box, text="📋 Paste", width=74, height=30, corner_radius=8,
            font=(FONT_MAIN, 11, "bold"), command=self.paste_clipboard
        )
        self.btn_inline_paste.grid(row=0, column=2, padx=(0, 4))

        self.btn_inline_clear = ctk.CTkButton(
            self.query_box, text="✖", width=34, height=30, corner_radius=8,
            font=(FONT_MAIN, 12, "bold"), command=self.clear_query
        )
        self.btn_inline_clear.grid(row=0, column=3, padx=(0, 6))
        self.bind_focus_glow(self.query_box, self.entry_query)

        # Input Bar 2 (Channel URL - 44px)
        self.channel_box = ctk.CTkFrame(self.input_card, height=44, corner_radius=8, border_width=1)
        self.channel_box.grid(row=2, column=0, padx=16, pady=(0, 14), sticky="ew")
        self.channel_box.grid_columnconfigure(1, weight=1)
        self.channel_box.grid_propagate(False)

        self.channel_icon = ctk.CTkLabel(self.channel_box, text="📺", font=(FONT_MAIN, 15), width=36)
        self.channel_icon.grid(row=0, column=0, padx=(6, 2))

        self.entry_channel = ctk.CTkEntry(
            self.channel_box, border_width=0, fg_color="transparent",
            font=(FONT_MAIN, 12), placeholder_text="Channel URL (விரும்பினால்: https://www.youtube.com/@ChannelName)"
        )
        self.entry_channel.grid(row=0, column=1, sticky="nsew", padx=(2, 6))
        self.bind_focus_glow(self.channel_box, self.entry_channel)

        # Options + Save Path Group + Primary CTA
        self.opt_card = ctk.CTkFrame(self, corner_radius=12, border_width=1)
        self.opt_card.grid(row=2, column=0, padx=16, pady=6, sticky="ew")
        self.opt_card.grid_columnconfigure(2, weight=1)

        top_opt = ctk.CTkFrame(self.opt_card, fg_color="transparent")
        top_opt.grid(row=0, column=0, columnspan=4, padx=16, pady=(12, 8), sticky="ew")
        top_opt.grid_columnconfigure(2, weight=1)

        self.format_seg = ctk.CTkSegmentedButton(
            top_opt, values=["MP4", "MP3"], corner_radius=8, width=120, font=(FONT_MAIN, 12, "bold")
        )
        self.format_seg.set("MP4")
        self.format_seg.grid(row=0, column=0, padx=(0, 10))

        self.quality_menu = ctk.CTkOptionMenu(
            top_opt, values=["Best", "1080p", "720p"], corner_radius=8, width=105, height=34, font=(FONT_MAIN, 12, "bold")
        )
        self.quality_menu.set("Best")
        self.quality_menu.grid(row=0, column=1, padx=(0, 12))

        # Save Path Input Group (Path + Browse attached)
        self.path_group = ctk.CTkFrame(top_opt, height=36, corner_radius=8, border_width=1)
        self.path_group.grid(row=0, column=2, sticky="ew")
        self.path_group.grid_columnconfigure(0, weight=1)

        self.path_lbl = ctk.CTkLabel(self.path_group, text=self.download_dir, font=(FONT_MAIN, 11), anchor="w")
        self.path_lbl.grid(row=0, column=0, padx=10, sticky="ew")

        self.btn_browse = ctk.CTkButton(
            self.path_group, text="📂 Browse", width=96, height=32, corner_radius=8,
            font=(FONT_MAIN, 12, "bold"), command=self.browse_dir
        )
        self.btn_browse.grid(row=0, column=1, padx=2, pady=2)

        # Action Row (Outline Preview + Primary CTA Download)
        act_row = ctk.CTkFrame(self.opt_card, fg_color="transparent")
        act_row.grid(row=1, column=0, columnspan=4, padx=16, pady=(0, 14), sticky="ew")

        self.btn_preview = ctk.CTkButton(
            act_row, text="🔍 Preview", width=128, height=40, corner_radius=8,
            border_width=1.5, font=(FONT_MAIN, 12, "bold"), command=self.start_preview
        )
        self.btn_preview.pack(side="right", padx=(10, 0))

        self.btn_download = ctk.CTkButton(
            act_row, text="⬇ Download", width=165, height=42, corner_radius=8,
            font=(FONT_MAIN, 13, "bold"), command=self.start_download
        )
        self.btn_download.pack(side="right")

        # Progress + Stats
        self.prog_card = ctk.CTkFrame(self, corner_radius=12, border_width=1)
        self.prog_card.grid(row=3, column=0, padx=16, pady=6, sticky="ew")
        self.prog_card.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(self.prog_card, height=12, corner_radius=8)
        self.progress_bar.set(0)
        self.progress_bar.grid(row=0, column=0, padx=16, pady=(12, 6), sticky="ew")

        stats_row = ctk.CTkFrame(self.prog_card, fg_color="transparent")
        stats_row.grid(row=1, column=0, padx=16, pady=(0, 10), sticky="ew")

        self.stat_pct = ctk.CTkLabel(stats_row, text="0%", font=(FONT_MAIN, 12, "bold"))
        self.stat_pct.pack(side="left", padx=(0, 18))
        self.stat_speed = ctk.CTkLabel(stats_row, text="Speed: --", font=(FONT_MAIN, 12))
        self.stat_speed.pack(side="left", padx=(0, 18))
        self.stat_eta = ctk.CTkLabel(stats_row, text="ETA: --", font=(FONT_MAIN, 12))
        self.stat_eta.pack(side="left", padx=(0, 18))
        self.stat_size = ctk.CTkLabel(stats_row, text="Size: --", font=(FONT_MAIN, 12))
        self.stat_size.pack(side="left")

        self.btn_toggle_log = ctk.CTkButton(
            stats_row, text="Hide Log", width=84, height=26, corner_radius=8,
            fg_color="transparent", font=(FONT_MAIN, 11), command=self.toggle_log
        )
        self.btn_toggle_log.pack(side="right")

        self.btn_clear_log = ctk.CTkButton(
            stats_row, text="Clear Log", width=84, height=26, corner_radius=8,
            fg_color="transparent", font=(FONT_MAIN, 11), command=self.clear_log
        )
        self.btn_clear_log.pack(side="right", padx=(0, 4))

        # Live Log
        self.log_card = ctk.CTkFrame(self, corner_radius=12, border_width=1)
        self.log_card.grid(row=4, column=0, padx=16, pady=6, sticky="nsew")
        self.log_card.grid_columnconfigure(0, weight=1)
        self.log_card.grid_rowconfigure(0, weight=1)

        self.log_box = ctk.CTkTextbox(self.log_card, font=(FONT_MONO, 11), corner_radius=8)
        self.log_box.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Recent Downloads + Ghost Utility Buttons
        self.hist_card = ctk.CTkFrame(self, corner_radius=12, border_width=1)
        self.hist_card.grid(row=5, column=0, padx=16, pady=(6, 14), sticky="ew")
        self.hist_card.grid_columnconfigure(0, weight=1)

        hist_hdr = ctk.CTkFrame(self.hist_card, fg_color="transparent")
        hist_hdr.grid(row=0, column=0, padx=14, pady=(8, 4), sticky="ew")

        self.hist_title = ctk.CTkLabel(hist_hdr, text="Recent Downloads", font=(FONT_MAIN, 12, "bold"))
        self.hist_title.pack(side="left")

        self.btn_open_folder = ctk.CTkButton(
            hist_hdr, text="📁 Open Folder", height=26, corner_radius=8,
            fg_color="transparent", font=(FONT_MAIN, 11, "bold"), command=self.open_folder
        )
        self.btn_open_folder.pack(side="right")

        self.btn_copy_path = ctk.CTkButton(
            hist_hdr, text="📋 Copy Last Path", height=26, corner_radius=8,
            fg_color="transparent", font=(FONT_MAIN, 11, "bold"), command=self.copy_last_path
        )
        self.btn_copy_path.pack(side="right", padx=(0, 6))

        self.hist_list_frame = ctk.CTkFrame(self.hist_card, fg_color="transparent")
        self.hist_list_frame.grid(row=1, column=0, padx=14, pady=(0, 10), sticky="ew")

        self.set_hand_cursor(
            self.theme_btn, self.btn_inline_paste, self.btn_inline_clear,
            self.btn_browse, self.btn_preview, self.btn_download,
            self.btn_toggle_log, self.btn_clear_log, self.btn_open_folder, self.btn_copy_path
        )

    def apply_theme(self):
        p = PALETTES[self.theme_mode]
        self.configure(fg_color=p["bg"])

        for card in (self.header_card, self.input_card, self.opt_card, self.prog_card, self.log_card, self.hist_card):
            card.configure(fg_color=p["card"], border_color=p["border"])

        for box in (self.query_box, self.channel_box):
            box.configure(fg_color=p["input_bg"], border_color=p["border"])

        self.path_group.configure(fg_color=p["input_bg"], border_color=p["border"])

        for lbl in (self.brand_lbl, self.query_icon, self.channel_icon, self.path_lbl,
                    self.stat_pct, self.stat_speed, self.stat_eta, self.stat_size, self.hist_title):
            lbl.configure(text_color=p["text"])

        self.entry_query.configure(text_color=p["text"])
        self.entry_channel.configure(text_color=p["text"])

        self.btn_download.configure(fg_color=p["cta"], hover_color=p["cta_hover"], text_color="#FFFFFF")
        self.btn_preview.configure(
            fg_color=p["outline_fg"], border_color=p["outline_border"],
            hover_color=p["outline_hover"], text_color=p["outline_border"]
        )

        for btn in (self.theme_btn, self.btn_inline_paste, self.btn_inline_clear, self.btn_browse):
            btn.configure(fg_color=p["border"], hover_color=p["ghost_hover"], text_color=p["text"])

        for ghost in (self.btn_toggle_log, self.btn_clear_log, self.btn_open_folder, self.btn_copy_path):
            ghost.configure(fg_color="transparent", hover_color=p["ghost_hover"], text_color=p["muted"])

        self.log_box.configure(fg_color=p["log_bg"], text_color=p["log_fg"])

    def toggle_theme(self):
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"
        self.apply_theme()

    def on_mode_change(self, mode):
        if mode == "Direct URL":
            self.query_icon.configure(text="🔗")
            self.entry_query.configure(placeholder_text="https://www.youtube.com/watch?v=... அல்லது Shorts URL")
        elif mode == "Title Search":
            self.query_icon.configure(text="🔍")
            self.entry_query.configure(placeholder_text="வீடியோ தலைப்பை (Title) உள்ளிடவும்...")
        else:
            self.query_icon.configure(text="🔍")
            self.entry_query.configure(placeholder_text="Channel-க்குள் தேட வேண்டிய Keyword உள்ளிடவும்...")

    def set_status(self, text, color):
        self.after(0, lambda: self.status_pill.configure(text=f"● {text}", fg_color=color))

    def append_log(self, text):
        def _write():
            self.log_box.insert("end", text)
            self.log_box.see("end")
            self.parse_progress(text)
        self.after(0, _write)

    def parse_progress(self, line):
        m = re.search(r"\[download\]\s+(\d+(?:\.\d+)?)%", line)
        if m:
            pct = float(m.group(1))
            self.progress_bar.set(min(pct / 100.0, 1.0))
            self.stat_pct.configure(text=f"{pct:.1f}%")
        spd = re.search(r"at\s+([0-9.]+\s*[KMG]i?B/s)", line)
        if spd:
            self.stat_speed.configure(text=f"Speed: {spd.group(1)}")
        eta = re.search(r"ETA\s+([0-9:]+)", line)
        if eta:
            self.stat_eta.configure(text=f"ETA: {eta.group(1)}")
        sz = re.search(r"of\s+~?([0-9.]+\s*[KMG]i?B)", line)
        if sz:
            self.stat_size.configure(text=f"Size: {sz.group(1)}")
        merged = re.search(r'Merging formats into "(.+?)"', line)
        if merged:
            self.last_file_path = merged.group(1)
        dest = re.search(r"\[download\] Destination:\s+(.+)", line)
        if dest and not self.last_file_path:
            self.last_file_path = dest.group(1).strip()

    def paste_clipboard(self):
        try:
            clip = self.clipboard_get().strip()
        except Exception:
            return
        if not clip:
            return
        if "/@" in clip or "/channel/" in clip or "/c/" in clip:
            self.entry_channel.delete(0, "end")
            self.entry_channel.insert(0, clip)
            self.mode_seg.set("Channel + Keyword")
            self.on_mode_change("Channel + Keyword")
        else:
            self.entry_query.delete(0, "end")
            self.entry_query.insert(0, clip)
            if clip.startswith("http"):
                self.mode_seg.set("Direct URL")
                self.on_mode_change("Direct URL")

    def clear_query(self):
        self.entry_query.delete(0, "end")

    def copy_last_path(self):
        if self.last_file_path:
            self.clipboard_clear()
            self.clipboard_append(self.last_file_path)

    def browse_dir(self):
        selected = filedialog.askdirectory(initialdir=self.download_dir)
        if selected:
            self.download_dir = selected
            self.path_lbl.configure(text=self.download_dir)

    def open_folder(self):
        os.startfile(self.download_dir)

    def toggle_log(self):
        self.log_visible = not self.log_visible
        if self.log_visible:
            self.log_card.grid()
            self.btn_toggle_log.configure(text="Hide Log")
        else:
            self.log_card.grid_remove()
            self.btn_toggle_log.configure(text="Show Log")

    def clear_log(self):
        self.log_box.delete("1.0", "end")

    def render_history(self):
        for w in self.hist_list_frame.winfo_children():
            w.destroy()
        if not self.history:
            ctk.CTkLabel(self.hist_list_frame, text="இன்னும் டவுன்லோட் வரலாறு இல்லை.", font=(FONT_MAIN, 11)).pack(anchor="w")
            return
        for item in self.history:
            row = ctk.CTkFrame(self.hist_list_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)
            title = item.get("title", "Video")
            path = item.get("path", "")
            ctk.CTkLabel(row, text=f"• {title[:78]}", font=(FONT_MAIN, 11), anchor="w").pack(side="left", fill="x", expand=True)
            btn = ctk.CTkButton(
                row, text="▶ Play", width=68, height=24, corner_radius=8,
                font=(FONT_MAIN, 11, "bold"),
                command=lambda p=path: os.startfile(p) if os.path.exists(p) else None,
            )
            self.set_hand_cursor(btn)
            btn.pack(side="right")

    def run_yt_dlp(self, args, is_download=False):
        cmd = [sys.executable, "-m", "yt_dlp"] + args
        self.set_status("Downloading..." if is_download else "Searching...", "#2563EB")
        self.append_log(f"\n>>> {' '.join(cmd)}\n\n")

        startupinfo = None
        creationflags = 0
        if os.name == "nt":
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            startupinfo.wShowWindow = subprocess.SW_HIDE
            creationflags = subprocess.CREATE_NO_WINDOW

        try:
            proc = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                startupinfo=startupinfo, creationflags=creationflags,
            )
            for line in proc.stdout:
                self.append_log(line)
            rc = proc.wait()
            if rc == 0:
                self.after(0, lambda: self.progress_bar.set(1.0))
                self.set_status("Done", "#16A34A")
                self.append_log("\n✅ பணி வெற்றிகரமாக முடிந்தது!\n")
                if is_download and self.last_file_path:
                    base = os.path.basename(self.last_file_path)
                    self.after(0, lambda b=base, p=self.last_file_path: self.save_history(b, p))
                try:
                    winsound.MessageBeep(winsound.MB_OK)
                except Exception:
                    pass
            else:
                self.set_status("Error", "#DC2626")
                self.append_log(f"\n⚠️ பிழை ஏற்பட்டது (Code: {rc})\n")
        except Exception as e:
            self.set_status("Error", "#DC2626")
            self.append_log(f"\n❌ பிழை: {e}\n")

    def start_preview(self):
        ch = self.entry_channel.get().strip()
        kw = self.entry_query.get().strip()
        if not ch or not kw:
            self.append_log("\n⚠️ Channel URL மற்றும் Keyword இரண்டையும் உள்ளிடவும்.\n")
            return
        videos_url = ch.rstrip("/") + "/videos"
        args = ["--newline", "--flat-playlist", "--match-title", kw, "--print", "%(webpage_url)s | %(title)s", videos_url]
        threading.Thread(target=self.run_yt_dlp, args=(args, False), daemon=True).start()

    def start_download(self):
        query = self.entry_query.get().strip()
        ch = self.entry_channel.get().strip()
        if not query:
            self.append_log("\n⚠️ Video URL, Title அல்லது Keyword உள்ளிடவும்.\n")
            return

        self.last_file_path = ""
        self.after(0, lambda: self.progress_bar.set(0))
        out_tpl = os.path.join(self.download_dir, "%(uploader)s - %(title)s.%(ext)s")

        is_audio = self.format_seg.get() == "MP3"
        qual = self.quality_menu.get()

        if is_audio:
            fmt_args = ["--newline", "-f", "ba", "--extract-audio", "--audio-format", "mp3"]
        else:
            if qual == "1080p":
                fmt_spec = "bv*[height<=1080]+ba/b[height<=1080]/b"
            elif qual == "720p":
                fmt_spec = "bv*[height<=720]+ba/b[height<=720]/b"
            else:
                fmt_spec = "bv*+ba/b"
            fmt_args = ["--newline", "-f", fmt_spec, "--merge-output-format", "mp4"]

        mode = self.mode_seg.get()
        if query.startswith("http://") or query.startswith("https://"):
            target = [query]
        elif mode == "Channel + Keyword" and ch:
            target = [ch.rstrip("/") + "/videos", "--match-title", query, "--playlist-items", "1"]
        else:
            target = [f"ytsearch1:{query}"]

        args = fmt_args + ["-o", out_tpl] + target
        threading.Thread(target=self.run_yt_dlp, args=(args, True), daemon=True).start()


if __name__ == "__main__":
    app = SIMJMediaFetcher()
    app.mainloop()

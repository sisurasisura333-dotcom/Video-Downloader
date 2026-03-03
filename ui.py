import tkinter as tk
from tkinter import ttk, messagebox
import yt_dlp
import os
import threading
import requests
from PIL import Image, ImageTk
from io import BytesIO
import subprocess
import sys

#  downloads folder
download_folder = os.path.join(os.getcwd(), "downloads")
os.makedirs(download_folder, exist_ok=True)


class ProDownloader:

    def __init__(self, root):

        self.root = root
        self.root.title("Video Downloader PRO MAX")
        self.root.geometry("650x750")
        self.root.configure(bg="#121212")
        self.root.resizable(False, False)

        self.create_ui()

    def create_ui(self):

        style = ttk.Style()
        style.theme_use("default")

        title = tk.Label(
            self.root,
            text="Video Downloader PRO MAX",
            font=("Segoe UI", 18, "bold"),
            bg="#121212",
            fg="white"
        )
        title.pack(pady=10)

        self.url_entry = tk.Entry(
            self.root,
            width=65,
            font=("Segoe UI", 11),
            bg="#1e1e1e",
            fg="white",
            insertbackground="white"
        )
        self.url_entry.pack(pady=10)

        ttk.Button(
            self.root,
            text="Preview Video",
            command=self.preview_video
        ).pack(pady=5)

        self.thumbnail_label = tk.Label(self.root, bg="#121212")
        self.thumbnail_label.pack(pady=10)

        self.title_label = tk.Label(
            self.root,
            text="",
            wraplength=600,
            font=("Segoe UI", 12, "bold"),
            bg="#121212",
            fg="white"
        )
        self.title_label.pack()

        self.duration_label = tk.Label(
            self.root,
            text="",
            bg="#121212",
            fg="white"
        )
        self.duration_label.pack()

        self.size_label = tk.Label(
            self.root,
            text="",
            bg="#121212",
            fg="white"
        )
        self.size_label.pack()

        # Quality selector
        tk.Label(
            self.root,
            text="Select Quality:",
            bg="#121212",
            fg="white"
        ).pack(pady=5)

        self.quality = ttk.Combobox(
            self.root,
            values=[
                "Best",
                "1080p",
                "720p",
                "Audio MP3"
            ],
            state="readonly"
        )

        self.quality.set("Best")
        self.quality.pack()

        # Progress bar
        self.progress = ttk.Progressbar(
            self.root,
            length=500,
            mode="determinate"
        )
        self.progress.pack(pady=15)

        self.progress_label = tk.Label(
            self.root,
            text="0%",
            bg="#121212",
            fg="white"
        )
        self.progress_label.pack()

        self.speed_label = tk.Label(
            self.root,
            text="",
            bg="#121212",
            fg="white"
        )
        self.speed_label.pack()

        self.status_label = tk.Label(
            self.root,
            text="Ready",
            bg="#121212",
            fg="white"
        )
        self.status_label.pack(pady=10)

        ttk.Button(
            self.root,
            text="Download",
            command=self.start_download
        ).pack(pady=5)

        ttk.Button(
            self.root,
            text="Open Downloads Folder",
            command=self.open_folder
        ).pack(pady=5)

    # preview
    def preview_video(self):

        url = self.url_entry.get()

        if not url:
            messagebox.showerror("Error", "Enter URL")
            return

        try:

            with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                info = ydl.extract_info(url, download=False)

            title = info.get("title")
            duration = info.get("duration", 0)
            thumbnail = info.get("thumbnail")
            filesize = info.get("filesize") or info.get("filesize_approx")

            mins, secs = divmod(duration, 60)

            self.title_label.config(text=title)
            self.duration_label.config(
                text=f"Duration: {mins}:{secs:02d}"
            )

            if filesize:
                size_mb = filesize / 1024 / 1024
                self.size_label.config(
                    text=f"Size: {size_mb:.2f} MB"
                )

            response = requests.get(thumbnail)
            img = Image.open(BytesIO(response.content))
            img = img.resize((480, 270))

            photo = ImageTk.PhotoImage(img)

            self.thumbnail_label.config(image=photo)
            self.thumbnail_label.image = photo

            self.status_label.config(text="Preview loaded")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # progress
    def progress_hook(self, d):

        if d['status'] == 'downloading':

            downloaded = d.get('downloaded_bytes', 0)
            total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)

            if total > 0:
                percent = downloaded / total * 100

                self.progress['value'] = percent
                self.progress_label.config(
                    text=f"{percent:.1f}%"
                )

            speed = d.get('speed')

            if speed:
                speed_mb = speed / 1024 / 1024
                self.speed_label.config(
                    text=f"Speed: {speed_mb:.2f} MB/s"
                )

            self.status_label.config(text="Downloading...")
            self.root.update_idletasks()

        elif d['status'] == 'finished':

            self.progress['value'] = 100
            self.progress_label.config(text="100%")
            self.status_label.config(text="Download complete")

            messagebox.showinfo(
                "Success",
                f"Saved to:\n{download_folder}"
            )

    # select format
    def get_format(self):

        q = self.quality.get()

        if q == "Best":
            return "best"

        elif q == "1080p":
            return "bestvideo[height<=1080]+bestaudio/best[height<=1080]"

        elif q == "720p":
            return "bestvideo[height<=720]+bestaudio/best[height<=720]"

        elif q == "Audio MP3":
            return "bestaudio/best"

    # download
    def download_video(self):

        url = self.url_entry.get()

        ydl_opts = {
            'format': self.get_format(),
            'outtmpl': os.path.join(
                download_folder,
                '%(title)s.%(ext)s'
            ),
            'progress_hooks': [self.progress_hook],
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def start_download(self):

        self.progress['value'] = 0
        self.status_label.config(text="Starting...")

        thread = threading.Thread(
            target=self.download_video
        )

        thread.start()

    def open_folder(self):

        if sys.platform == "win32":
            os.startfile(download_folder)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", download_folder])
        else:
            subprocess.Popen(["xdg-open", download_folder])


root = tk.Tk()
app = ProDownloader(root)
root.mainloop()
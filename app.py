from flask import Flask, render_template, request, jsonify
import yt_dlp
import os
import threading

app = Flask(__name__)

DOWNLOAD_FOLDER = "downloads"
progress_percent = 0
download_status = "idle"
last_error = None

if not os.path.exists(DOWNLOAD_FOLDER):
    os.makedirs(DOWNLOAD_FOLDER)


def progress_hook(d):
    global progress_percent, download_status

    if d['status'] == 'downloading':
        download_status = "downloading"
        percent = d.get('_percent_str', '0%')
        percent = percent.replace('%', '').strip()
        try:
            progress_percent = int(float(percent))
        except:
            progress_percent = 0

        print(f"Downloading: {progress_percent}%")

    elif d['status'] == 'finished':
        progress_percent = 100
        download_status = "completed"
        print("Download finished!")


def download_video(url):
    global progress_percent, download_status, last_error
    progress_percent = 0
    download_status = "downloading"
    last_error = None

    ydl_opts = {
        'outtmpl': f'{DOWNLOAD_FOLDER}/%(title)s.%(ext)s',
        'format': 'best',
        'progress_hooks': [progress_hook],
        'ffmpeg_location': 'ffmpeg',  # uses system ffmpeg
        'quiet': True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    except Exception as e:
        download_status = "error"
        last_error = str(e)
        print(f"Download error: {last_error}")


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/download", methods=["POST"])
def download():
    url = request.form["url"]

    thread = threading.Thread(target=download_video, args=(url,))
    thread.start()

    return jsonify({"status": "started"})


@app.route("/progress")
def progress():
    global progress_percent, download_status, last_error
    return jsonify({
        "progress": progress_percent,
        "status": download_status,
        "error": last_error
    })


if __name__ == "__main__":
    app.run(debug=True)

from pathlib import Path
import threading
import uuid
from flask import Flask, jsonify, render_template, request
import yt_dlp

ROOT = Path(__file__).resolve().parent
DEFAULT_DOWNLOADS = Path.home() / "storage" / "downloads"
if not DEFAULT_DOWNLOADS.exists():
    DEFAULT_DOWNLOADS = Path.home() / "Downloads"
DEFAULT_DOWNLOADS.mkdir(parents=True, exist_ok=True)

app = Flask(__name__)
jobs = {}
jobs_lock = threading.Lock()
ALLOWED_PLATFORMS = {"TikTok", "YouTube", "Instagram", "Other"}
FORMATS = {
    "best": "bestvideo+bestaudio/best",
    "1080": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
    "720": "bestvideo[height<=720]+bestaudio/best[height<=720]",
    "480": "bestvideo[height<=480]+bestaudio/best[height<=480]",
    "audio": "bestaudio/best",
}

@app.get("/")
def index():
    return render_template("index.html", default_folder=str(DEFAULT_DOWNLOADS))

def worker(job_id, platform, url, quality, folder):
    try:
        target = Path(folder).expanduser()
        target.mkdir(parents=True, exist_ok=True)

        def hook(data):
            with jobs_lock:
                if data.get("status") == "downloading":
                    pct = data.get("_percent_str", "").strip()
                    jobs[job_id]["message"] = "Downloading… " + pct
                elif data.get("status") == "finished":
                    jobs[job_id]["message"] = "Finalizing file…"

        options = {
            "outtmpl": str(target / f"{platform}_%(title).160B [%(id)s].%(ext)s"),
            "format": FORMATS.get(quality, FORMATS["best"]),
            "noplaylist": True,
            "merge_output_format": "mp4",
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [hook],
        }
        if quality == "audio":
            options["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        with yt_dlp.YoutubeDL(options) as downloader:
            downloader.download([url])
        with jobs_lock:
            jobs[job_id].update(done=True, message="Download complete ✓")
    except Exception as exc:
        with jobs_lock:
            jobs[job_id].update(done=True, error=str(exc)[:500],
                                message="Download failed")

@app.post("/api/download")
def start_download():
    data = request.get_json(silent=True) or {}
    url = str(data.get("url", "")).strip()
    if not url.startswith(("https://", "http://")):
        return jsonify(error="Enter a valid http/https URL."), 400
    platform = str(data.get("platform", "Other"))
    if platform not in ALLOWED_PLATFORMS:
        platform = "Other"
    quality = str(data.get("quality", "best"))
    if quality not in FORMATS:
        quality = "best"
    folder = str(data.get("folder", str(DEFAULT_DOWNLOADS))).strip() or str(DEFAULT_DOWNLOADS)
    job_id = uuid.uuid4().hex
    with jobs_lock:
        jobs[job_id] = {"done": False, "message": "Connecting…"}
    threading.Thread(target=worker, args=(job_id, platform, url, quality, folder),
                     daemon=True).start()
    return jsonify(id=job_id)

@app.get("/api/status/<job_id>")
def download_status(job_id):
    with jobs_lock:
        job = jobs.get(job_id)
        if job is None:
            return jsonify(done=True, error="Unknown download job."), 404
        return jsonify(job)

if __name__ == "__main__":
    print("\\nTEAM CAPTAIN DOWNLOADER website running at http://127.0.0.1:5000\\n")
    app.run(host="127.0.0.1", port=5000, threaded=True)

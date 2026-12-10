import json
import re
import shutil
from urllib.parse import parse_qs, urlsplit
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Semaphore
from analysis import HERE, analyze

slot = Semaphore(1)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        data = (HERE/"index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def event(self, **data):
        self.wfile.write((json.dumps(data)+"\n").encode())
        self.wfile.flush()

    def youtube(self):
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                raise ValueError("Check the URL length.")
            link = urlsplit(self.rfile.read(size).decode().strip())
            if link.scheme not in ("http", "https"):
                raise ValueError("Enter a YouTube URL.")
            parts = link.path.strip("/").split("/")
            video_id = ""
            if link.hostname == "youtu.be":
                video_id = parts[0]
            elif link.hostname in ("youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"):
                if parts == ["watch"]:
                    video_id = parse_qs(link.query).get("v", [""])[0]
                elif len(parts) == 2 and parts[0] in ("shorts","live","embed"):
                    video_id = parts[1]
            if not re.fullmatch(r"[A-Za-z0-9_-]{11}",video_id):
                raise ValueError("Enter an individual YouTube video URL.")
        except ValueError as exc:
            return self.youtube_error(400, str(exc))
        if not slot.acquire(False):
            return self.youtube_error(409, "Another video is being processed.")
        try:
            from yt_dlp import YoutubeDL
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder)/"preview.mp4"
                options = {
                    "outtmpl": str(path), "noplaylist": True, "socket_timeout": 20,
                    "js_runtimes": {"node": {}}, "quiet": True, "retries": 2,
                    "format": "bestvideo[ext=mp4][vcodec^=avc1][height<=1080]+bestaudio[ext=m4a]/best[ext=mp4][vcodec^=avc1]/bestvideo[ext=mp4][vcodec^=avc1]",
                    "merge_output_format": "mp4",
                    "match_filter": lambda info, *, incomplete=False: "Wait until the live stream has ended." if info.get("is_live") else None,
                }
                with YoutubeDL(options) as downloader:
                    downloader.extract_info("https://www.youtube.com/watch?v="+video_id, download=True)
                if not path.is_file():
                    raise ValueError("Only completed videos are supported.")
                with path.open("rb") as stream:
                    self.send_response(200)
                    self.send_header("Content-Type","video/mp4")
                    self.send_header("Content-Length",str(path.stat().st_size))
                    self.send_header("X-Video-Id",video_id)
                    self.end_headers()
                    shutil.copyfileobj(stream,self.wfile,1024*1024)
        except ConnectionError:
            pass
        except Exception as exc:
            self.youtube_error(422, str(exc))
        finally:
            slot.release()

    def youtube_error(self, status, message):
        data = json.dumps({"error": message}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path not in ("/analyze", "/youtube"):
            return self.send_error(404)
        if self.headers.get("Origin") != f"http://127.0.0.1:{self.server.server_port}" or self.headers.get("X-Dana") != "1":
            return self.send_error(403)
        try:
            if self.path == "/youtube":
                return self.youtube()
            remaining = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self.send_error(400)
        if not 0 < remaining <= 12*1024**3:
            return self.send_error(413)
        try:
            confidence = float(self.headers.get("X-Detection-Confidence", "0.5"))
        except ValueError:
            return self.send_error(400, "Invalid confidence")
        if confidence not in {i / 10 for i in range(1, 10)}:
            return self.send_error(400, "Choose 0.1 through 0.9 in steps of 0.1")
        if not slot.acquire(False):
            return self.send_error(409, "Analysis in progress")
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.end_headers()
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder)/"input.video"
                with path.open("wb") as output:
                    while remaining:
                        chunk = self.rfile.read(min(remaining, 1024**2))
                        if not chunk:
                            raise ConnectionError()
                        remaining -= len(chunk)
                        output.write(chunk)
                self.event(message="Video received. Starting pose analysis.")
                for row in analyze(path, confidence=confidence):
                    self.event(**row)
                self.event(done=True)
        except (BrokenPipeError, ConnectionError):
            pass
        except Exception as exc:
            self.event(error=str(exc))
        finally:
            slot.release()

if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1",0), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(url, flush=True)
        webbrowser.open(url)
        server.serve_forever()


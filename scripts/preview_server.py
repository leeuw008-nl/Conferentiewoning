"""
Lokale previewserver zonder browsercache, met opname-eindpunt voor de loopviewer.

Gebruik (vanuit de projectmap):  python3 scripts/preview_server.py [poort]
Daarna: http://localhost:8765/preview/viewer.html

Opname (door wandelen.html?route=1&opname=<naam>):
  PUT /opname/start?fps=25&naam=<naam>   start ffmpeg (JPEG-beelden via stdin -> H.264 mp4)
  PUT /opname/beeld                      één JPEG-beeld (binair of als data-URL)
  PUT /opname/stop                       ffmpeg afsluiten; antwoord = pad van de mp4
Uitvoer: output/video/<naam>.mp4
"""
import base64
import re
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
OPNAME = {"proc": None, "pad": None, "n": 0}


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, must-revalidate")
        self.send_header("Expires", "0")
        super().end_headers()

    def _antwoord(self, tekst, code=200):
        data = tekst.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_PUT(self):
        url = urlparse(self.path)
        lengte = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(lengte) if lengte else b""
        if url.path == "/opname/start":
            q = parse_qs(url.query)
            fps = int(q.get("fps", ["25"])[0])
            naam = re.sub(r"[^A-Za-z0-9_-]+", "_", q.get("naam", ["route"])[0]) or "route"
            if naam in ("1", "true"):
                naam = "sterkamp_route"
            uit = ROOT / "output" / "video" / f"{naam}.mp4"
            uit.parent.mkdir(parents=True, exist_ok=True)
            OPNAME["proc"] = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps),
                 "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                 "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(uit)],
                stdin=subprocess.PIPE)
            OPNAME.update(pad=uit, n=0)
            return self._antwoord("gestart")
        if url.path == "/opname/beeld" and OPNAME["proc"]:
            if body.startswith(b"data:"):                      # canvas.toDataURL(): base64-JPEG
                body = base64.b64decode(body.split(b",", 1)[1])
            OPNAME["proc"].stdin.write(body)
            OPNAME["n"] += 1
            return self._antwoord(str(OPNAME["n"]))
        if url.path == "/opname/stop" and OPNAME["proc"]:
            OPNAME["proc"].stdin.close()
            OPNAME["proc"].wait()
            OPNAME["proc"] = None
            return self._antwoord(str(OPNAME["pad"].relative_to(ROOT)))
        return self._antwoord("onbekend", 404)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    with ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(ROOT))) as httpd:
        print(f"Preview op http://localhost:{port}/preview/viewer.html (zonder cache, met opname)")
        httpd.serve_forever()

"""Máy chủ tĩnh nhỏ cho trang xuất biểu đồ: phục vụ thư mục được chỉ định, và POST /save?name=<tên> (data URL PNG) ghi <tên>.png vào đó.
Chỉ nghe ở localhost. Dùng: python save_server.py <port> <thư mục>"""
import base64
import re
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PORT, ROOT = int(sys.argv[1]), Path(sys.argv[2]).resolve()


class H(SimpleHTTPRequestHandler):
    def do_POST(self):
        u = urlparse(self.path)
        name = parse_qs(u.query).get("name", [""])[0]
        if u.path != "/save" or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", name):
            self.send_response(400); self.end_headers(); return
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        png = base64.b64decode(body.split(",", 1)[1])
        (ROOT / f"{name}.png").write_bytes(png)
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")


ThreadingHTTPServer(("127.0.0.1", PORT), partial(H, directory=str(ROOT))).serve_forever()

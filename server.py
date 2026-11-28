"""节拍器页面的本地服务：静态文件 + /hit 记录。

启动：
    python server.py
监听 127.0.0.1:8801

页面点「到了」-> POST /hit -> 追加一行到 hits.jsonl
岸读 hits.jsonl 就知道：第几秒、当时 BPM、停了几秒。
"""

import json
import os
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))
HITS = os.path.join(ROOT, "hits.jsonl")
PORT = int(os.environ.get("METRO_PORT", "8801"))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def do_POST(self):
        if self.path.split("?")[0] != "/hit":
            self.send_error(404, "not found")
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length).decode("utf-8", "ignore")
            try:
                data = json.loads(body)
            except ValueError:
                data = {"raw": body}
            data["serverAt"] = round(time.time(), 3)
            with open(HITS, "a", encoding="utf-8") as f:
                f.write(json.dumps(data, ensure_ascii=False) + "\n")
            payload = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
        except Exception as exc:  # noqa: BLE001
            self.send_error(500, str(exc))

    def log_message(self, *args):
        pass  # 静默


if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"listening http://127.0.0.1:{PORT}/  (hits -> {HITS})", flush=True)
    srv.serve_forever()

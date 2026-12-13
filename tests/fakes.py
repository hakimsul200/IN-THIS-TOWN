"""Local fake Telegram + GitHub servers so the bot can be tested without the internet."""
import base64
import json
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer


class World:
    def __init__(self):
        self.updates, self.sent, self.dispatches, self.files, self.cancelled, self.rerun = [], [], [], {}, [], []
        self.jobs = []
        self.run_id = 777
        self.repo_files = {}
        self.uid = 0

    def msg(self, chat=42, **kw):
        self.uid += 1
        self.updates.append({"update_id": self.uid, "message": dict({"chat": {"id": chat}}, **kw)})


def make(world):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, obj, code=200):
            b = json.dumps(obj).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def _body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(n).decode() if n else ""

        def do_POST(self):
            p, body = self.path, self._body()
            if "/bot" in p and not p.startswith("/repos"):
                method = p.split("/")[-1]
                q = dict(urllib.parse.parse_qsl(body))
                if method == "getUpdates":
                    off = int(q.get("offset", 0))
                    out = [u for u in world.updates if u["update_id"] >= off]
                    return self._send({"ok": True, "result": out})
                if method == "sendMessage":
                    world.sent.append(q["text"]); return self._send({"ok": True, "result": {"message_id": 1}})
                if method == "getFile":
                    return self._send({"ok": True, "result": {"file_path": "files/" + q["file_id"]}})
            if p.endswith("/dispatches"):
                world.dispatches.append(json.loads(body)); return self._send({})
            if p.endswith("/cancel"):
                world.cancelled.append(p); return self._send({})
            if p.endswith("/rerun-failed-jobs"):
                world.rerun.append(p); return self._send({})
            self._send({"error": p}, 404)

        def do_GET(self):
            p = self.path
            if "/file/bot" in p:
                data = world.files.get(p.split("/")[-1], b"data"); self.send_response(200); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
            if "/actions/workflows/" in p and "/runs" in p:
                return self._send({"workflow_runs": [{"id": world.run_id, "display_title": "render " + (world.dispatches[-1]["inputs"]["job_id"] if world.dispatches else ""), "name": "render"}]})
            if p.endswith("/jobs?per_page=100"):
                return self._send({"jobs": world.jobs})
            if "/logs" in p:
                data = b"line1\nTraceback (most recent call last):\nKeyError: 'bill'\n"; self.send_response(200); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data); return
            if "/contents/" in p:
                path = p.split("/contents/")[1].split("?")[0]
                if path in world.repo_files:
                    return self._send({"content": base64.b64encode(world.repo_files[path].encode()).decode(), "sha": "s%d" % len(world.repo_files[path])})
                return self._send({"message": "Not Found"}, 404)
            self._send({"error": p}, 404)

        def do_PUT(self):
            body = json.loads(self._body()); path = self.path.split("/contents/")[1]
            world.repo_files[path] = base64.b64decode(body["content"]).decode(); self._send({})

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv

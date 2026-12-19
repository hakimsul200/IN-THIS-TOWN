"""Telegram Bot API over plain urllib (no packages needed in the bot job)."""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.telegram.org"


def call(token, method, params=None, timeout=40):
    data = urllib.parse.urlencode(params or {}).encode()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{API}/bot{token}/{method}", data=data), timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(2 + attempt * 3)
                continue
            try:
                return json.load(e)
            except ValueError:
                return {"ok": False, "description": str(e)}
        except (urllib.error.URLError, TimeoutError, OSError):
            time.sleep(1 + attempt)
    return {"ok": False, "description": "network"}


def send(token, chat, text):
    return call(token, "sendMessage", {"chat_id": chat, "text": text, "parse_mode": "HTML", "disable_web_page_preview": "true"})


def updates(token, offset, wait=25):
    r = call(token, "getUpdates", {"offset": offset, "timeout": wait, "allowed_updates": json.dumps(["message"])}, timeout=wait + 15)
    return r.get("result", []) if r.get("ok") else []


def file_path(token, file_id):
    r = call(token, "getFile", {"file_id": file_id})
    return r["result"]["file_path"] if r.get("ok") else None


def download(token, file_id, dest):
    p = file_path(token, file_id)
    if not p:
        return False
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    with urllib.request.urlopen(f"{API}/file/bot{token}/{p}", timeout=120) as r, open(dest, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    return True

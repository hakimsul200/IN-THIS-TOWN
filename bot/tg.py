"""Tiny Telegram Bot API client (standard library only). TG_API overrides the base URL (tests use a local fake)."""
import json
import os
import urllib.parse
import urllib.request

BASE = os.environ.get("TG_API", "https://api.telegram.org")


def _url(token, method):
    return "%s/bot%s/%s" % (BASE, token, method)


def call(token, method, params=None, timeout=60):
    data = urllib.parse.urlencode({k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in (params or {}).items()}).encode()
    with urllib.request.urlopen(urllib.request.Request(_url(token, method), data=data), timeout=timeout) as r:
        out = json.loads(r.read().decode())
    if not out.get("ok"):
        raise RuntimeError("telegram %s failed: %s" % (method, out))
    return out["result"]


def send(token, chat, text, **kw):
    return call(token, "sendMessage", dict(chat_id=chat, text=text, parse_mode="HTML", disable_web_page_preview="true", **kw))


def updates(token, offset, wait=25):
    return call(token, "getUpdates", dict(offset=offset, timeout=wait, allowed_updates=["message"]), timeout=wait + 15)


def download(token, file_id, dest):
    info = call(token, "getFile", dict(file_id=file_id))
    url = "%s/file/bot%s/%s" % (BASE, token, info["file_path"])
    with urllib.request.urlopen(url, timeout=120) as r, open(dest, "wb") as f:
        while True:
            b = r.read(1 << 16)
            if not b:
                break
            f.write(b)
    return dest

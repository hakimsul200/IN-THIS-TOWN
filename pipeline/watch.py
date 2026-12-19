"""Runs next to the chunk jobs: sends the 25 / 50 / 75 % messages and a time estimate once the first chunk is done."""
import json
import math
import os
import sys
import time
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _tg import say  # noqa: E402


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"})
    return json.load(urllib.request.urlopen(req, timeout=30))


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def main():
    chat, every = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60
    repo, run = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_RUN_ID"]
    sent, eta_sent = set(), False
    t_end = time.time() + 340 * 60
    while time.time() < t_end:
        time.sleep(every)
        try:
            jobs = api(f"/repos/{repo}/actions/runs/{run}/jobs?per_page=100")["jobs"]
        except Exception:  # noqa: BLE001
            continue
        chunks = [j for j in jobs if j["name"].startswith("render (")]
        if not chunks:
            continue
        done = [j for j in chunks if j.get("conclusion") == "success"]
        pct = int(len(done) / len(chunks) * 100)
        if done and not eta_sent:
            eta_sent = True
            secs = max(j["completed_at"] and ts(j["completed_at"]) - ts(j["started_at"]) for j in done)
            waves = math.ceil(len(chunks) / 20)
            left = secs * max(0, waves - 1) + secs * 0.5 + 240
            say(chat, f"⏳ İlk parça {secs / 60:.0f} dk'da bitti. Tahmini kalan süre: ~{max(5, left / 60):.0f} dk (birleştirme dahil).")
        for p in (25, 50, 75):
            if pct >= p and p not in sent:
                sent.add(p)
                say(chat, f"🎬 Çizim %{p} tamam.")
        if len(done) == len(chunks) or any(j["name"] == "finish" and j.get("status") != "queued" for j in jobs):
            break


if __name__ == "__main__":
    main()

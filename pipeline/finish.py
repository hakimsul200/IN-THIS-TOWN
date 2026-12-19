"""Publish the video as a GitHub release asset and send the link. The bot deletes it 24 h after the first download."""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _tg import say  # noqa: E402


def run_seconds():
    try:
        req = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/actions/runs/{os.environ['GITHUB_RUN_ID']}", headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "Accept": "application/vnd.github+json"})
        d = json.load(urllib.request.urlopen(req, timeout=30))
        return time.time() - datetime.fromisoformat(d["run_started_at"].replace("Z", "+00:00")).timestamp()
    except Exception:  # noqa: BLE001
        return 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--chat", required=True)
    ap.add_argument("--job", required=True)
    ap.add_argument("--prepared", required=True)
    ap.add_argument("--chunks", required=True)
    a = ap.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"]
    prep = json.load(open(a.prepared, encoding="utf-8"))
    tag = f"video-{a.job}"
    subprocess.check_call(["gh", "release", "create", tag, f"{a.video}#final.mp4", "--repo", repo, "--title", f"Video {a.job}", "--notes", "Indirdikten 24 saat sonra otomatik silinir.", "--latest=false"])
    mb = os.path.getsize(a.video) / 1e6
    secs = run_seconds()
    link = f"https://github.com/{repo}/releases/download/{tag}/final.mp4"
    txt = (f"✅ <b>Video hazır!</b>\n\n🔗 {link}\n\n{prep['width']}×{prep['height']} • {prep['fps']} fps • {mb:.0f} MB"
           + (f" • çizim süresi ~{int(secs // 60)} dk" if secs else "") + "\nLink, indirdikten 24 saat sonra silinir. İndirmeyi unutma.")
    if prep.get("mode") == "test":
        spf = []
        for p in os.listdir(a.chunks):
            if p.endswith(".json"):
                s = json.load(open(os.path.join(a.chunks, p)))
                spf.append(s["seconds"] / max(1, s["frames"]))
        if spf:
            per_frame = sum(spf) / len(spf)
            # rough: full quality has ~7x the pixels (cost grows ~ pixels^0.7) and twice the frames; 20 machines in parallel
            est = (3600 * per_frame * 3.9 / 20 + 240) / 60
            txt += f"\n\n⏱ Kaba tahmin: 1 dakikalık video tam kalitede (2K, 60 fps) yaklaşık {est:.0f}-{est * 2:.0f} dk sürer. (Test kare başına {per_frame:.1f} sn ölçtü.)"
    say(a.chat, txt)


if __name__ == "__main__":
    main()

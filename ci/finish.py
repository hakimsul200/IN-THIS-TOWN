"""Last job: publish the video as a GitHub release asset and send the download link (never the video itself).

    python ci/finish.py --video final.mp4 --chat 123 --job j2612111200 --minutes 52
GH_BIN overrides the `gh` command (tests use a fake).
"""
import argparse
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bot"))
import messages as M  # noqa: E402
import tg  # noqa: E402

GH = os.environ.get("GH_BIN", "gh")
KEEP_DAYS = 3


def publish(video, job, repo):
    tag = "video-" + job
    subprocess.run([GH, "release", "create", tag, video, "--repo", repo, "--title", "Video " + job,
                    "--notes", "Rendered automatically. This release is deleted after %d days." % KEEP_DAYS], check=True)
    return "https://github.com/%s/releases/download/%s/%s" % (repo, tag, os.path.basename(video))


def cleanup(repo, now=None):
    now = now or time.time()
    out = subprocess.run([GH, "release", "list", "--repo", repo, "--json", "tagName,createdAt", "--limit", "100"],
                         capture_output=True, text=True)
    if out.returncode:
        return 0
    n = 0
    for r in json.loads(out.stdout or "[]"):
        if not r["tagName"].startswith("video-"):
            continue
        ts = time.mktime(time.strptime(r["createdAt"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
        if now - ts > KEEP_DAYS * 86400:
            subprocess.run([GH, "release", "delete", r["tagName"], "--repo", repo, "--yes", "--cleanup-tag"])
            n += 1
    return n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--chat", required=True)
    ap.add_argument("--job", required=True)
    ap.add_argument("--minutes", type=float, default=0)
    a = ap.parse_args()
    repo = os.environ["GITHUB_REPOSITORY"]
    link = publish(a.video, a.job, repo)
    tg.send(os.environ["TELEGRAM_TOKEN"], a.chat, M.wrap(M.final(link, a.minutes, os.path.getsize(a.video) / 1e6)))
    cleanup(repo)

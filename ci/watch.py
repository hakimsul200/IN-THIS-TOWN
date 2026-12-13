"""Runs next to the chunk jobs: tells Telegram when 25 %, 50 % and 75 % of the chunks are finished."""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bot"))
import gh  # noqa: E402
import messages as M  # noqa: E402
import tg  # noqa: E402


def watch(chat, every=60, limit=6 * 3600):
    token, ght, repo, rid = os.environ["TELEGRAM_TOKEN"], os.environ["GH_TOKEN"], os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_RUN_ID"]
    sent, t0 = set(), time.time()
    while time.time() - t0 < limit:
        jobs = gh.run_jobs(ght, repo, rid)
        chunks = [j for j in jobs if j["name"].startswith("render")]
        if chunks:
            done = sum(1 for j in chunks if j.get("conclusion") == "success")
            pct = int(100 * done / len(chunks))
            for m in (25, 50, 75):
                if pct >= m and m not in sent:
                    sent.add(m)
                    tg.send(token, chat, M.wrap(M.progress(m)))
            if all(j.get("status") == "completed" for j in chunks):
                return
        time.sleep(every)


if __name__ == "__main__":
    watch(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 60)

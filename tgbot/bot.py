"""Telegram bot: MP3 + story.json in, a link to the finished video out.

Runs for a few minutes per GitHub Actions run (cron-job.org wakes it every couple of minutes). Needs:
TELEGRAM_TOKEN, GH_TOKEN (the workflow's GITHUB_TOKEN), GITHUB_REPOSITORY, optional TOKEN_EXPIRES, TELEGRAM_CHAT_ID (lock to one chat).
"""
import html
import os
import sys
import time
import traceback
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gh  # noqa: E402
import messages as M  # noqa: E402
import tg  # noqa: E402
from state import State  # noqa: E402

AUDIO_EXT = (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac", ".flac", ".oga")
RENDER = "render.yml"
MAX_BYTES = 20 * 1024 * 1024
DOWNLOADED_KEEP_HOURS = 24
UNUSED_KEEP_DAYS = 10


def _now():
    return time.time()


def _ts(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()


class Bot:
    def __init__(self, token, gh_token, repo, ref="main", st=None, tgmod=tg, ghmod=gh):
        self.t, self.g, self.repo, self.ref = token, gh_token, repo, ref
        self.st = st or State().load()
        self.tg, self.gh = tgmod, ghmod

    # ---------------------------------------------------------------- helpers
    def say(self, chat, text):
        self.tg.send(self.t, chat, M.wrap(text))

    def _run(self):
        j = self.st.d.get("job")
        if not j:
            return None
        if j.get("run_id"):
            return j["run_id"]
        r = self.gh.run_of_job(self.g, self.repo, RENDER, j["id"])
        if r:
            j["run_id"] = r["id"]
            self.st.dirty = True
            return r["id"]
        return None

    def _jobs(self):
        rid = self._run()
        return (rid, self.gh.run_jobs(self.g, self.repo, rid)) if rid else (None, [])

    # ---------------------------------------------------------------- commands
    def cmd_start(self, chat):
        self.say(chat, M.START)

    def cmd_status(self, chat):
        j = self.st.d.get("job")
        if not j:
            return self.say(chat, M.NO_JOB)
        rid, jobs = self._jobs()
        chunks = [x for x in jobs if x["name"].startswith("render (")]
        if not chunks:
            return self.say(chat, "⏳ Çizim hazırlanıyor, birazdan parçalar başlayacak.")
        done = sum(1 for x in chunks if x.get("conclusion") == "success")
        failed = sum(1 for x in chunks if x.get("conclusion") in ("failure", "cancelled"))
        running = sum(1 for x in chunks if x.get("status") == "in_progress")
        pct = min(99, int(done / len(chunks) * 100))
        if any(x["name"] == "finish" and x.get("status") == "in_progress" for x in jobs):
            pct = 99
        note = "çiziliyor" if running else "sırada"
        if failed:
            note = f"{failed} parça takıldı, /devam yaz"
        self.say(chat, M.status(pct, done, len(chunks), note))

    def cmd_cancel(self, chat):
        rid = self._run()
        if rid:
            self.gh.cancel(self.g, self.repo, rid)
        self.st.d["job"] = None
        self.st.dirty = True
        self.say(chat, M.CANCELLED)

    def cmd_clear(self, chat):
        for k in ("voice", "story"):
            self.st.d[k] = None
        self.st.dirty = True
        self.say(chat, M.CLEARED)

    def cmd_devam(self, chat):
        rid = self._run()
        if rid and self.gh.rerun_failed(self.g, self.repo, rid):
            return self.say(chat, M.RESUMED)
        self.say(chat, M.NOTHING_TO_RESUME)

    def cmd_log(self, chat):
        err = self.st.d.get("last_error")
        if not err:
            return self.say(chat, "Kayıtlı bir hata yok.")
        self.say(chat, "🔎 <b>Son hata</b>\n<pre>" + html.escape(err[:1500]) + "</pre>")

    def _capture_error(self, rid, jobs):
        """name the failed job and step and keep the last error lines of its log (shown by /log)"""
        bad = [x for x in jobs if x.get("conclusion") == "failure"]
        if not bad:
            return
        x = next((b for b in bad if b["name"].startswith("render (")), bad[0])
        step = next((s["name"] for s in x.get("steps", []) if s.get("conclusion") == "failure"), "?")
        lines = [l.split("Z ", 1)[-1].strip() for l in self.gh.job_log(self.g, self.repo, x.get("id", 0)).splitlines()]
        hits = [l for l in lines if l and ("rror" in l or "ailed" in l or "annot" in l or "not found" in l or "issing" in l)]
        tail = (hits or [l for l in lines if l])[-8:]
        self.st.d["last_error"] = f"{x['name']} › {step}\n" + "\n".join(l[:220] for l in tail)

    def cmd_test(self, chat):
        if self._busy():
            return self.say(chat, M.BUSY)
        self._dispatch(chat, test=True)

    # ---------------------------------------------------------------- jobs
    def _busy(self):
        j = self.st.d.get("job")
        if not j:
            return False
        rid, _ = self._jobs()
        if not rid:
            return _now() - j.get("t", 0) < 600  # dispatched a moment ago
        for r in self.gh.runs(self.g, self.repo, RENDER, 5):
            if r["id"] == rid:
                if r.get("status") == "completed":
                    self.st.d["job"] = None
                    self.st.dirty = True
                    return False
                return True
        return False

    def _dispatch(self, chat, test=False):
        s = self.st.d
        job_id = time.strftime("j%y%m%d%H%M%S", time.gmtime())
        ok = self.gh.dispatch(self.g, self.repo, RENDER, self.ref, {
            "job_id": job_id, "chat": str(chat), "test": "true" if test else "false",
            "voice_file_id": "" if test else s["voice"]["id"], "story_file_id": "" if test else s["story"]["id"]})
        if not ok:
            return self.say(chat, "⚠️ Çizim başlatılamadı (GitHub izin vermedi). /log yaz.")
        s["job"] = {"id": job_id, "t": _now(), "test": test, "run_id": None}
        if not test:
            s["voice"] = s["story"] = None
        self.st.dirty = True
        self.say(chat, M.STARTING)

    # ---------------------------------------------------------------- incoming
    def on_message(self, m):
        chat = m["chat"]["id"]
        s = self.st.d
        if s.get("chat") is None:
            if os.environ.get("TELEGRAM_CHAT_ID") and str(chat) != os.environ["TELEGRAM_CHAT_ID"]:
                return
            s["chat"] = chat
            self.st.dirty = True
        elif s["chat"] != chat:
            return
        text = (m.get("text") or "").strip()
        if text.startswith("/"):
            cmd = text.split()[0].split("@")[0].lower()
            fn = {"/start": self.cmd_start, "/status": self.cmd_status, "/cancel": self.cmd_cancel, "/clear": self.cmd_clear,
                  "/devam": self.cmd_devam, "/log": self.cmd_log, "/test": self.cmd_test}.get(cmd)
            if fn:
                return fn(chat)
            return self.say(chat, M.START)
        kind, fid, size = self._file_of(m)
        if not kind:
            return
        if size and size > MAX_BYTES:
            return self.say(chat, M.TOO_BIG)
        s[kind] = {"id": fid}
        self.st.dirty = True
        if s.get("story") and s.get("voice"):
            if self._busy():
                return self.say(chat, M.BUSY)
            return self._dispatch(chat)
        self.say(chat, M.NEED_VOICE if kind == "story" else M.NEED_STORY)

    @staticmethod
    def _file_of(m):
        """-> ('story'|'voice', file_id, size) or (None, None, 0)"""
        if m.get("voice"):
            return "voice", m["voice"]["file_id"], m["voice"].get("file_size", 0)
        if m.get("audio"):
            return "voice", m["audio"]["file_id"], m["audio"].get("file_size", 0)
        d = m.get("document")
        if d:
            name = (d.get("file_name") or "").lower()
            mime = (d.get("mime_type") or "").lower()
            if name.endswith(".json") or mime == "application/json":
                return "story", d["file_id"], d.get("file_size", 0)
            if name.endswith(AUDIO_EXT) or mime.startswith("audio/"):
                return "voice", d["file_id"], d.get("file_size", 0)
        return None, None, 0

    # ---------------------------------------------------------------- silent self-repair
    def babysit(self):
        """a finished-but-failed render is retried twice without a word; only after that one short message"""
        j = self.st.d.get("job")
        rid = self._run() if j else None
        if not rid:
            return
        r = next((x for x in self.gh.runs(self.g, self.repo, RENDER, 5) if x["id"] == rid), None)
        if not r or r.get("status") != "completed":
            return
        concl = r.get("conclusion")
        if concl == "success" or concl == "cancelled":
            self.st.d["job"] = None
            self.st.dirty = True
            return
        if rid in self.st.d.setdefault("reported", []):
            self.st.d["job"] = None
            self.st.dirty = True
            return
        _, jobs = self._jobs()
        self._capture_error(rid, jobs)
        if any(x["name"] == "prepare" and x.get("conclusion") == "failure" for x in jobs):
            self.st.d["job"] = None  # unusable story: the bot already told why, retrying cannot help
            self.st.dirty = True
            return
        n = j.get("retries", 0)
        if n < 2 and self.gh.rerun_failed(self.g, self.repo, rid):
            j["retries"] = n + 1
        else:
            self.st.d["reported"] = (self.st.d.get("reported", []) + [rid])[-20:]
            self.st.d["job"] = None
            self.st.push()  # on the server before the message goes out, so no second bot run repeats it
            if self.st.d.get("chat"):
                self.say(self.st.d["chat"], M.GAVE_UP)
        self.st.dirty = True

    # ---------------------------------------------------------------- housekeeping
    def cleanup(self):
        """delete a finished video 24 h after its first download (or 10 days if nobody ever took it)"""
        reg = self.st.d.setdefault("releases", {})
        for rel in self.gh.releases(self.g, self.repo):
            tag = rel.get("tag_name", "")
            if not tag.startswith("video-"):
                continue
            ent = reg.setdefault(tag, {"seen": None})
            dl = sum(a.get("download_count", 0) for a in rel.get("assets", []))
            if dl > 0 and not ent["seen"]:
                ent["seen"] = _now()
                self.st.dirty = True
            gone = (ent["seen"] and _now() - ent["seen"] >= DOWNLOADED_KEEP_HOURS * 3600) or (not ent["seen"] and _now() - _ts(rel["created_at"]) >= UNUSED_KEEP_DAYS * 86400)
            if gone:
                self.gh.delete_release(self.g, self.repo, rel)
                reg.pop(tag, None)
                self.st.dirty = True

    def safely(self, fn):
        """housekeeping must never take the bot down; the reason is kept for /log"""
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            self.st.d["last_error"] = f"{fn.__name__}: {type(e).__name__}: {e}"
            print("error in", fn.__name__, e, file=sys.stderr)

    def run(self, seconds):
        end = _now() + seconds
        self.safely(self.cleanup)
        self.safely(self.babysit)
        if self.st.dirty:
            self.st.push()
            self.st.dirty = False
        last_check = _now()
        while _now() < end:
            if _now() - last_check > 60:
                last_check = _now()
                self.safely(self.babysit)
            ups = self.tg.updates(self.t, self.st.d["offset"], wait=int(max(1, min(25, end - _now()))))
            for u in ups:
                self.st.d["offset"] = u["update_id"] + 1
                self.st.dirty = True
                if u.get("message"):
                    try:
                        self.on_message(u["message"])
                    except Exception as e:  # noqa: BLE001  a bad message must never stop the bot
                        self.st.d["last_error"] = f"bot: {type(e).__name__}: {e}\n" + traceback.format_exc()[-600:]
                        print("error:", e, file=sys.stderr)
                        chat = (u["message"].get("chat") or {}).get("id")
                        if chat and chat == self.st.d.get("chat"):
                            self.say(chat, "⚠️ Komut çalışmadı. /log yaz.")
            if self.st.dirty:
                self.st.push()
                self.st.dirty = False
        return 0


def main():
    token, gh_token, repo = os.environ["TELEGRAM_TOKEN"], os.environ["GH_TOKEN"], os.environ["GITHUB_REPOSITORY"]
    secs = int(sys.argv[1]) if len(sys.argv) > 1 else 270
    Bot(token, gh_token, repo, os.environ.get("GITHUB_REF_NAME", "main")).run(secs)


if __name__ == "__main__":
    main()

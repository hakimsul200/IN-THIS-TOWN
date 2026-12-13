"""Telegram bot: MP3 + story.json in, a link to the finished video out. Runs for a few minutes per GitHub Actions run.

Environment: TELEGRAM_TOKEN, GH_TOKEN (the workflow's GITHUB_TOKEN), GITHUB_REPOSITORY, optional TOKEN_EXPIRES,
TELEGRAM_CHAT_ID (lock to one chat; otherwise the first chat that sends /start becomes the owner).
"""
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gh  # noqa: E402
import messages as M  # noqa: E402
import tg  # noqa: E402
from state import State  # noqa: E402

AUDIO_EXT = (".mp3", ".wav", ".m4a", ".ogg", ".opus", ".aac", ".flac")
RENDER = "render.yml"


class Bot:
    def __init__(self, token, gh_token, repo, st=None):
        self.t, self.g, self.repo = token, gh_token, repo
        self.st = st or State(gh_token, repo).load()

    # ------------------------------------------------------------ helpers
    def say(self, chat, text):
        tg.send(self.t, chat, M.wrap(text))

    def _run(self):
        s = self.st.d
        if s.get("run_id"):
            return s["run_id"]
        if s.get("job"):
            r = gh.latest_run(self.g, self.repo, RENDER, s["job"])
            if r:
                s["run_id"] = r["id"]
                return r["id"]
        return None

    def _jobs(self):
        rid = self._run()
        return (rid, gh.run_jobs(self.g, self.repo, rid)) if rid else (None, [])

    # ------------------------------------------------------------ commands
    def cmd_start(self, chat):
        self.say(chat, M.START)

    def cmd_status(self, chat):
        s = self.st.d
        if not s.get("job"):
            return self.say(chat, M.NO_JOB)
        rid, jobs = self._jobs()
        chunks = [j for j in jobs if j["name"].startswith("render")]
        if not chunks:
            return self.say(chat, M.status(0, 0, 0, "hazırlanıyor") if jobs else "⏳ Çizim sıraya alındı, birazdan başlayacak.")
        done = sum(1 for j in chunks if j.get("conclusion") == "success")
        failed = sum(1 for j in chunks if j.get("conclusion") in ("failure", "cancelled"))
        pct = min(99, int(100 * done / len(chunks)))
        fin = [j for j in jobs if j["name"].startswith("finish")]
        if fin and fin[0].get("conclusion") == "success":
            pct = 100
        state = "takıldı, /devam yaz" if failed and not any(j.get("status") != "completed" for j in chunks) else "çiziliyor"
        self.say(chat, M.status(done, len(chunks), pct, state))

    def cmd_cancel(self, chat):
        rid = self._run()
        if not rid:
            return self.say(chat, M.NO_JOB)
        try:
            gh.cancel(self.g, self.repo, rid)
        except Exception:  # noqa: BLE001
            pass
        self.st.d.update(job=None, run_id=None, milestones=[])
        self.say(chat, M.CANCELLED)

    def cmd_clear(self, chat):
        rid = self._run()
        if rid:
            try:
                gh.cancel(self.g, self.repo, rid)
            except Exception:  # noqa: BLE001
                pass
        self.st.d.update(voice=None, story=None, job=None, run_id=None, milestones=[])
        self.say(chat, M.CLEARED)

    def cmd_devam(self, chat):
        rid, jobs = self._jobs()
        if not rid or not any(j.get("conclusion") in ("failure", "cancelled") for j in jobs):
            return self.say(chat, M.NO_FAILED)
        gh.rerun_failed(self.g, self.repo, rid)
        self.say(chat, M.RESUMED)

    def cmd_log(self, chat):
        rid, jobs = self._jobs()
        bad = [j for j in jobs if j.get("conclusion") == "failure"]
        if not bad:
            return self.say(chat, "Kayıtlı hata yok.")
        j = bad[0]
        steps = [s["name"] for s in j.get("steps", []) if s.get("conclusion") == "failure"]
        tail = ""
        try:
            req = urllib.request.Request(gh.BASE + "/repos/%s/actions/jobs/%s/logs" % (self.repo, j["id"]),
                                         headers={"Authorization": "Bearer " + self.g})
            with urllib.request.urlopen(req, timeout=60) as r:
                lines = [re.sub(r"^\S+Z ", "", x) for x in r.read().decode(errors="replace").splitlines() if x.strip()]
            tail = "\n".join(lines[-14:])
        except Exception:  # noqa: BLE001
            pass
        self.say(chat, "🔎 <b>Son hata</b> (%s)\nAdım: %s\n<pre>%s</pre>" % (j["name"], ", ".join(steps) or "?", _esc(tail[-1500:])))

    def cmd_test(self, chat):
        if self._running():
            return self.say(chat, M.ALREADY_RUNNING)
        self._start(chat, test=True)

    # ------------------------------------------------------------ files
    def _running(self):
        rid, jobs = self._jobs()
        if not rid:
            return False
        return any(j.get("status") != "completed" for j in jobs) or not jobs

    def _start(self, chat, test=False):
        s = self.st.d
        job_id = "j" + time.strftime("%y%m%d%H%M%S", time.gmtime())
        inputs = {"job_id": job_id, "chat": str(chat), "test": "true" if test else "false",
                  "voice_file_id": "", "story_file_id": "", "story_text": ""}
        if not test:
            inputs["voice_file_id"] = s["voice"]["file_id"]
            if s["story"].get("file_id"):
                inputs["story_file_id"] = s["story"]["file_id"]
            else:
                inputs["story_text"] = s["story"]["text"]
        gh.dispatch(self.g, self.repo, RENDER, inputs)
        s.update(job=job_id, run_id=None, started=time.time(), milestones=[], voice=None, story=None)
        self.say(chat, M.STARTING)

    def on_file(self, chat, msg):
        s = self.st.d
        doc = msg.get("document") or {}
        name = (doc.get("file_name") or "").lower()
        if msg.get("audio") or msg.get("voice") or name.endswith(AUDIO_EXT) or (doc.get("mime_type") or "").startswith("audio/"):
            f = msg.get("audio") or msg.get("voice") or doc
            s["voice"] = {"file_id": f["file_id"]}
            self.say(chat, M.GOT_VOICE + (" " + M.WAIT_OTHER_VOICE if not s.get("story") else ""))
        elif name.endswith(".json") or doc.get("mime_type") == "application/json":
            s["story"] = {"file_id": doc["file_id"]}
            self.say(chat, M.GOT_STORY + (" " + M.WAIT_OTHER_STORY if not s.get("voice") else ""))
        else:
            return self.say(chat, M.BAD_FILE)
        self._maybe_go(chat)

    def on_text(self, chat, text):
        t = text.strip()
        if t[:1] in "{[":
            try:
                json.loads(t)
            except Exception:  # noqa: BLE001
                return self.say(chat, M.fatal_story("yapıştırdığın metin geçerli JSON değil"))
            if len(t) > 60000:
                return self.say(chat, "Metin çok uzun, dosya olarak gönder.")
            self.st.d["story"] = {"text": t}
            self.say(chat, M.GOT_STORY + (" " + M.WAIT_OTHER_STORY if not self.st.d.get("voice") else ""))
            self._maybe_go(chat)

    def _maybe_go(self, chat):
        s = self.st.d
        if s.get("voice") and s.get("story"):
            if self._running():
                return self.say(chat, M.ALREADY_RUNNING)
            self._start(chat)

    # ------------------------------------------------------------ dispatch
    def handle(self, u):
        msg = u.get("message") or {}
        chat = (msg.get("chat") or {}).get("id")
        if chat is None:
            return
        lock = os.environ.get("TELEGRAM_CHAT_ID") or self.st.d.get("chat")
        text = (msg.get("text") or "").strip()
        cmd = text.split()[0].split("@")[0].lower() if text.startswith("/") else None
        if lock and str(lock) != str(chat):
            return
        if not lock and cmd == "/start":
            self.st.d["chat"] = chat
        elif not lock:
            return
        try:
            fn = {"/start": self.cmd_start, "/status": self.cmd_status, "/cancel": self.cmd_cancel, "/clear": self.cmd_clear,
                  "/devam": self.cmd_devam, "/log": self.cmd_log, "/test": self.cmd_test}.get(cmd)
            if fn:
                fn(chat)
            elif msg.get("audio") or msg.get("voice") or msg.get("document"):
                self.on_file(chat, msg)
            elif text and not cmd:
                self.on_text(chat, text)
        except Exception as e:  # noqa: BLE001  never leave the user without an answer
            print("handler error:", type(e).__name__, e, file=sys.stderr)
            try:
                self.say(chat, "⚠️ Bu komut şu an çalışmadı (%s). Biraz sonra tekrar dene." % type(e).__name__)
            except Exception:  # noqa: BLE001
                pass

    def run_once(self, seconds=240):
        end = time.time() + seconds
        while time.time() < end:
            ups = tg.updates(self.t, self.st.d["offset"], wait=max(1, min(25, int(end - time.time()))))
            for u in ups:
                self.st.d["offset"] = u["update_id"] + 1
                self.handle(u)
            if ups:
                self.st.save()
        self.st.save()


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    secs = int(sys.argv[1]) if len(sys.argv) > 1 else 240
    Bot(os.environ["TELEGRAM_TOKEN"], os.environ["GH_TOKEN"], os.environ["GITHUB_REPOSITORY"]).run_once(secs)

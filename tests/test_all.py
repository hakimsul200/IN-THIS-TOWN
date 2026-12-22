"""Run: python -m unittest discover -s tests -v   (no network, no GPU, no Whisper model needed)"""
import copy
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "pipeline"), os.path.join(ROOT, "tgbot")]
import align  # noqa: E402
import story_check  # noqa: E402
import timeline as tlm  # noqa: E402
from common import config, upper  # noqa: E402

STORY = json.load(open(os.path.join(ROOT, "tests", "data", "story_mini.json"), encoding="utf-8"))
RC = config("render.json")


def prep(story, lang="en"):
    s, fixes, errors = story_check.check(story)
    assert not errors, errors
    lines = [l["text"] for l in s["lines"]]
    words = align.fake_words(lines, lang)
    total = words[-1]["t1"] + RC["tail_seconds"]
    for sh in (x for l in s["lines"] for x in l["shots"]):
        sh["mood"] = sh.get("mood") or s["places"][sh["place"]].get("mood") or "day"
    return s, words, total


class Captions(unittest.TestCase):
    def test_default_caption_is_one_word_in_the_style_of_the_reference_video(self):
        words = align.fake_words(["Merhaba küçük kasaba"], "tr")
        caps = tlm.build_captions(words, "tr", config("caption.json"), 3)
        self.assertEqual([c["text"] for c in caps], ["Merhaba", "küçük", "kasaba"])

    def test_turkish_upper(self):
        self.assertEqual(upper("kurmuşlardı iğne ışık", "tr"), "KURMUŞLARDI İĞNE IŞIK")
        self.assertEqual(upper("it is", "en"), "IT IS")
        self.assertEqual(upper("مرحبا", "ar"), "مرحبا")

    def test_caption_is_what_was_said(self):
        lines = ["Seste poşet dedi, burada da poşet yazacak."]
        heard = [{"w": w, "t0": i * 0.4, "t1": i * 0.4 + 0.3} for i, w in enumerate("seste poşet dedi burada da poşet yazacak".split())]
        out = align.snap_to_script(heard, lines, "tr")
        self.assertEqual([w["w"] for w in out], ["Seste", "poşet", "dedi", "burada", "da", "poşet", "yazacak"])
        caps = tlm.build_captions(out, "tr", {**config("caption.json"), "uppercase": True, "max_words_per_caption": 3}, 4)
        self.assertTrue(all(c["text"] == c["text"].upper() for c in caps))
        self.assertNotIn("KİTAP", " ".join(c["text"] for c in caps))

    def test_misheard_word_keeps_what_was_heard_when_far_from_script(self):
        lines = ["bir poşet aldım"]
        heard = [{"w": "bir", "t0": 0, "t1": .2}, {"w": "kitap", "t0": .3, "t1": .5}, {"w": "aldım", "t0": .6, "t1": .8}]
        out = align.snap_to_script(heard, lines, "tr")
        self.assertEqual(out[1]["w"], "kitap")  # said "kitap": the caption must say kitap

    def test_unsaid_script_words_are_not_shown(self):
        lines = ["one two three four"]
        heard = [{"w": "one", "t0": 0, "t1": .2}, {"w": "four", "t0": .5, "t1": .7}]
        out = align.snap_to_script(heard, lines, "en")
        self.assertEqual([w["w"] for w in out], ["one", "four"])

    def test_groups_break_at_punctuation_and_lines(self):
        lines = ["Hello there, my friend.", "Next line now"]
        words = align.fake_words(lines, "en")
        caps = tlm.build_captions(words, "en", {**config("caption.json"), "uppercase": True, "max_words_per_caption": 3}, 6)
        self.assertEqual(caps[0]["text"], "HELLO THERE")
        self.assertTrue(all(len(c["text"].split()) <= 3 for c in caps))
        self.assertTrue(all(b["t0"] >= a["t1"] - 1e-6 for a, b in zip(caps, caps[1:])))


class Shots(unittest.TestCase):
    def test_every_cut_is_half_to_one_second(self):
        s, words, total = prep(copy.deepcopy(STORY))
        shots = tlm.build_shots(s, words, total, RC)
        d = [x["t1"] - x["t0"] for x in shots]
        self.assertLessEqual(max(d), 1.0 + 1e-6)
        self.assertGreaterEqual(sum(1 for x in d if x >= 0.5 - 1e-6), len(d) - 2)  # at most the odd leftover is shorter
        self.assertAlmostEqual(shots[0]["t0"], 0.0)
        self.assertAlmostEqual(shots[-1]["t1"], total, places=3)
        self.assertTrue(all(abs(a["t1"] - b["t0"]) < 1e-6 for a, b in zip(shots, shots[1:])))

    def test_object_is_shown_on_its_word(self):
        s, words, total = prep(copy.deepcopy(STORY))
        shots = tlm.build_shots(s, words, total, RC)
        pil = next(w for w in words if w["w"].lower() == "pillow")
        hit = [x for x in shots if x["cam"]["focus"] == "obj:pillow" and x["t0"] <= pil["t0"] + 0.06 and x["t1"] > pil["t0"]]
        self.assertTrue(hit, "camera must be on the pillow when 'pillow' is said")
        self.assertTrue(any(o["id"] == "pillow" for o in hit[0].get("objects", [])))

    def test_walking_continues_across_cuts(self):
        st = copy.deepcopy(STORY)
        st["lines"] = [{"text": "one two three four five six seven eight nine ten eleven twelve", "shots": [
            {"place": "street", "cam": {"focus": "gursel"}, "actors": {"gursel": {"at": [0, 0], "to": [6, 0], "act": "walk"}}}]}]
        s, words, total = prep(st)
        shots = tlm.build_shots(s, words, total, RC)
        xs = [x["actors"]["gursel"]["at"][0] for x in shots[:-1]]
        self.assertEqual(xs, sorted(xs))
        self.assertGreater(xs[-1], xs[0])


class Story(unittest.TestCase):
    def test_autofix_and_errors(self):
        st = copy.deepcopy(STORY)
        st["lines"][0]["shots"][0]["actors"]["gursel"]["act"] = "walk_to"
        st["lines"][0]["shots"][0]["actors"]["gursel"]["emo"] = "angry"
        st["places"]["street"]["items"].append({"part": "spaceship"})
        s, fixes, errors = story_check.check(st)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(fixes), 3)
        self.assertEqual(s["lines"][0]["shots"][0]["actors"]["gursel"]["act"], "walk")
        bad = copy.deepcopy(STORY)
        bad["lines"][0]["shots"][0]["place"] = "moon"
        self.assertTrue(story_check.check(bad)[2])
        self.assertTrue(story_check.check({"cast": {}})[2])


class FakeTG:
    def __init__(self):
        self.sent = []

    def send(self, token, chat, text):
        self.sent.append(text)

    def updates(self, *a, **k):
        return []


class FakeGH:
    def __init__(self):
        self.dispatched = []
        self.deleted = []
        self.rels = []
        self.jobs = []

    def dispatch(self, token, repo, wf, ref, inputs):
        self.dispatched.append(inputs)
        return True

    def run_of_job(self, *a):
        return {"id": 5}

    def run_jobs(self, *a):
        return self.jobs

    def runs(self, *a):
        return [{"id": 5, "status": "in_progress"}]

    def cancel(self, *a):
        return True

    def rerun_failed(self, *a):
        return True

    def job_log(self, *a):
        return "2026-12-20T08:44:01.1Z npm ok\n2026-12-20T08:44:02.2Z Error: Failed to launch the browser process! No usable sandbox!\n2026-12-20T08:44:02.3Z exit 1"

    def releases(self, *a):
        return self.rels

    def delete_release(self, token, repo, rel):
        self.deleted.append(rel["tag_name"])


class BotTests(unittest.TestCase):
    def make(self):
        import bot as B
        from state import State
        st = State(os.path.join("/tmp", "test_state.json"))
        st.d.update({"chat": None})
        b = B.Bot("T", "G", "o/r", "main", st=st, tgmod=FakeTG(), ghmod=FakeGH())
        return b

    def msg(self, **k):
        return {"chat": {"id": 7}, **k}

    def test_two_files_start_a_render(self):
        b = self.make()
        b.on_message(self.msg(document={"file_id": "S1", "file_name": "story_2dk.json", "file_size": 1000}))
        self.assertIn("MP3", b.tg.sent[-1])
        b.on_message(self.msg(document={"file_id": "V1", "file_name": "ses.wav", "file_size": 3_000_000}))
        self.assertEqual(b.gh.dispatched[0]["story_file_id"], "S1")
        self.assertEqual(b.gh.dispatched[0]["voice_file_id"], "V1")
        self.assertEqual(b.gh.dispatched[0]["test"], "false")
        self.assertIsNone(b.st.d["voice"])

    def test_busy_and_clear(self):
        b = self.make()
        b.on_message(self.msg(text="/test"))
        self.assertEqual(len(b.gh.dispatched), 1)
        b.on_message(self.msg(text="/test"))
        self.assertEqual(len(b.gh.dispatched), 1)
        self.assertIn("Zaten", b.tg.sent[-1])

    def test_too_big_and_other_chat(self):
        b = self.make()
        b.on_message(self.msg(audio={"file_id": "A", "file_size": 30_000_000}))
        self.assertIn("20 MB", b.tg.sent[-1])
        n = len(b.tg.sent)
        b.on_message({"chat": {"id": 99}, "text": "/start"})
        self.assertEqual(len(b.tg.sent), n)

    def test_status_and_footer(self):
        import messages as M
        M.TOKEN_EXPIRES = "13.03.2027"
        b = self.make()
        b.on_message(self.msg(text="/test"))
        b.gh.jobs = [{"name": "prepare", "status": "completed"}] + [{"name": f"render ({i})", "status": "completed", "conclusion": "success"} for i in range(3)] + [{"name": "render (3)", "status": "in_progress"}]
        b.on_message(self.msg(text="/status"))
        self.assertIn("%75", b.tg.sent[-1])
        self.assertIn("3 / 4", b.tg.sent[-1])
        self.assertIn("13.03.2027", b.tg.sent[-1])
        M.TOKEN_EXPIRES = ""

    def _failed_run(self, b, prepare_failed=False):
        b.on_message(self.msg(text="/test"))
        b.gh.runs = lambda *a: [{"id": 5, "status": "completed", "conclusion": "failure"}]
        b.gh.run_jobs = lambda *a: [{"id": 1, "name": "prepare", "conclusion": "failure" if prepare_failed else "success", "steps": []}, {"id": 2, "name": "render (1)", "conclusion": "failure", "steps": [{"name": "Draw chunk 1", "conclusion": "failure"}]}]
        calls = []
        b.gh.rerun_failed = lambda *a: calls.append(1) or True
        return calls

    def test_failed_render_is_retried_silently_twice_then_one_short_message(self):
        b = self.make()
        calls = self._failed_run(b)
        sent = len(b.tg.sent)
        b.babysit(); b.babysit()
        self.assertEqual(len(calls), 2)
        self.assertEqual(len(b.tg.sent), sent)  # not a word while retrying
        b.babysit()
        self.assertEqual(len(calls), 2)
        self.assertIn("çizilemedi", b.tg.sent[-1])
        self.assertEqual(len(b.tg.sent), sent + 1)
        self.assertIsNone(b.st.d["job"])

    def test_log_command_shows_the_real_reason_and_report_is_never_repeated(self):
        b = self.make()
        self._failed_run(b)
        for _ in range(3):
            b.babysit()
        self.assertIn("No usable sandbox", b.st.d["last_error"])
        self.assertIn("Draw chunk 1", b.st.d["last_error"])
        b.on_message(self.msg(text="/log"))
        self.assertIn("No usable sandbox", b.tg.sent[-1])
        n = len(b.tg.sent)
        b.st.d["job"] = {"id": "jx", "t": 0, "run_id": 5, "retries": 2}  # stale state coming back
        b.babysit()
        self.assertEqual(len(b.tg.sent), n)  # same run: no second "çizilemedi"

    def test_unusable_story_is_not_retried(self):
        b = self.make()
        calls = self._failed_run(b, prepare_failed=True)
        sent = len(b.tg.sent)
        b.babysit()
        self.assertEqual(calls, [])
        self.assertEqual(len(b.tg.sent), sent)

    def test_crashing_command_is_not_silent_and_housekeeping_cannot_kill_the_bot(self):
        b = self.make()
        b.on_message(self.msg(text="/start"))  # makes this chat the owner
        def boom(*a, **k):
            raise RuntimeError("boom")
        b.cmd_status = boom
        b.tg.updates = lambda *a, **k: ([{"update_id": 1, "message": self.msg(text="/status")}] if not getattr(b, "_once", False) and not setattr(b, "_once", True) else [])
        b.gh.releases = boom
        import bot as B
        t = [B._now()]
        B._now = lambda: t[0] if t[0] < t[0] + 0 else t[0]
        b.safely(b.cleanup)  # releases() raises: swallowed, kept for /log
        self.assertIn("boom", b.st.d["last_error"])
        try:
            b.on_message(self.msg(text="/status"))
        except RuntimeError:
            pass
        else:
            self.fail("the handler error should surface to run()")

    def test_start_message_is_one_short_line(self):
        b = self.make()
        b.on_message(self.msg(text="/test"))
        self.assertEqual(b.tg.sent[-1].strip(), "🎬 Çizim başladı.")

    def test_cleanup_24h_after_first_download(self):
        import bot as B
        b = self.make()
        rel = {"id": 1, "tag_name": "video-j1", "created_at": "2026-12-01T00:00:00Z", "assets": [{"download_count": 0}]}
        b.gh.rels = [rel]
        now = [B._ts("2026-12-02T00:00:00Z")]
        B._now = lambda: now[0]
        b.cleanup()
        self.assertEqual(b.gh.deleted, [])
        rel["assets"][0]["download_count"] = 1
        b.cleanup()  # first seen downloaded now
        now[0] += 23 * 3600
        b.cleanup()
        self.assertEqual(b.gh.deleted, [])
        now[0] += 2 * 3600
        b.cleanup()
        self.assertEqual(b.gh.deleted, ["video-j1"])


if __name__ == "__main__":
    unittest.main()

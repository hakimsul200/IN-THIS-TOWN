"""Step 1 of a render: story.json + voice recording -> a clip folder, word timings, and a list of 5-second chunks.

    python ci/prepare.py --story story.json --voice voice.mp3 --out work/prepared.json

Never crashes on a bad story.json: repairs are recorded in the report (work/report.json).
"""
import argparse
import importlib.util
import math
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import align  # noqa: E402
import validate_story as V  # noqa: E402
import autofix  # noqa: E402

STUB = '''import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
import plan_story  # noqa: E402
FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))
'''


def _story_module(d):
    spec = importlib.util.spec_from_file_location("story_job", os.path.join(d, "story.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _build_ok(d, plan, report):
    """Build every beat once (no drawing). A beat the engine cannot stage is simplified instead of crashing."""
    for attempt in range(3):
        C.save_json(os.path.join(d, "plan.json"), plan)
        st = _story_module(d)
        bad = []
        for i in range(len(st.SEGMENTS)):
            os.environ["SEG"] = str(i)
            try:
                st.build(i)
            except Exception as e:  # noqa: BLE001
                bad.append((i, "%s: %s" % (type(e).__name__, str(e)[:100])))
        if not bad:
            return st
        for i, why in bad:
            b = plan["beats"][i]
            if attempt == 0:
                report.append("beat %d could not be staged (%s): its actions were removed" % (i, why))
                b["do"] = []
            else:
                report.append("beat %d still failed (%s): drawn as a plain standing scene" % (i, why))
                b.update({"do": [], "place": {}, "set": "baseplate"})
                b.pop("shots", None)
    return _story_module(d)


def run(story_path, voice_path, out_json, name="job"):
    d = C.clip_dir(name)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(os.path.join(d, "audio"), exist_ok=True)
    plan, report, fatal = V.load(story_path)
    if fatal:
        C.save_json(out_json, {"ok": False, "fatal": fatal, "report": report})
        return 2
    # voice: kept exactly as recorded (normal speed). 48 kHz mono wav for the mixer, no tightening, no speed-up.
    vo = os.path.join(d, "audio", "vo.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice_path, "-ac", "1", "-ar", "48000", vo], check=True)
    script = V.script_text(plan)
    tm = align.align(vo, script)
    # the engine matches beat words to timing words in order: make beat texts consume the same word list
    C.save_json(os.path.join(d, "timings.json"), tm)
    open(os.path.join(d, "script.txt"), "w", encoding="utf8").write(script)
    open(os.path.join(d, "story.py"), "w").write(STUB)
    st = _build_ok(d, plan, report)
    def _reload(p):
        C.save_json(os.path.join(d, "plan.json"), p)
        return _story_module(d)
    try:
        left, st = autofix.fix(plan, _reload, report)
        if left:
            report.append("%d camera/overlap problem(s) could not be auto-fixed (drawn anyway)" % left)
        C.save_json(os.path.join(d, "plan.json"), plan)
        st = _story_module(d)
    except Exception as e:  # noqa: BLE001  a failing fixer must never stop a render
        report.append("camera auto-fix skipped (%s)" % type(e).__name__)
        st = _build_ok(d, plan, report)
    fps = C.FPS
    total_frames = int(round(tm["duration"] * fps))
    per = int(round(C.CHUNK_SECONDS * fps))
    segs = []
    for i, seg in enumerate(st.SEGMENTS):
        f0, f1 = st.frames_of(seg[1], seg[2])
        segs.append([i, f0, f1])
    chunks = []
    for k, g0 in enumerate(range(0, total_frames, per)):
        g1 = min(total_frames, g0 + per)
        parts = []
        for i, f0, f1 in segs:
            a, b = max(g0, f0), min(g1, f1)
            if b > a:
                parts.append({"seg": i, "a": a - f0 + 1, "b": b - f0, "g": a})  # local frames a..b (1-based), global start index
        chunks.append({"id": k, "g0": g0, "g1": g1, "parts": parts})
    info = {"ok": True, "name": name, "fps": fps, "res": C.RES, "samples": C.SAMPLES, "duration": tm["duration"],
            "frames": total_frames, "chunks": chunks, "beats": len(plan["beats"]), "report": report,
            "words": len(tm["words"])}
    C.save_json(out_json, info)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--story", required=True)
    ap.add_argument("--voice", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--name", default="job")
    a = ap.parse_args()
    sys.exit(run(a.story, a.voice, a.out, a.name))

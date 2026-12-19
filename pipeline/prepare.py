"""story.json + voice -> work/timeline.json (what the renderer plays) + work/prepared.json (chunks, frame counts, problems)."""
import argparse
import math
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align  # noqa: E402
import story_check  # noqa: E402
import timeline as tlm  # noqa: E402
from common import config, duration, load_json, save_json, tokens  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--story", required=True)
    ap.add_argument("--voice", default="none")
    ap.add_argument("--workdir", default="work")
    ap.add_argument("--mode", default="final", choices=["final", "test"])
    a = ap.parse_args()
    out_prep = os.path.join(a.workdir, "prepared.json")
    raw = load_json(a.story)
    if raw is None:
        save_json(out_prep, {"ok": False, "errors": ["story.json okunamadi (gecerli bir JSON degil)"]})
        return
    story, fixes, errors = story_check.check(raw)
    if errors:
        save_json(out_prep, {"ok": False, "errors": errors[:12], "fixes": len(fixes)})
        return
    rc, cc = config("render.json"), config("caption.json")
    prof = rc[a.mode]
    lines = [str(l["text"]).strip() for l in story["lines"]]
    lang = story.get("lang") or ""
    has_voice = a.voice != "none" and os.path.exists(a.voice) and os.path.getsize(a.voice) > 1000

    if has_voice:
        wav = os.path.join(a.workdir, "voice.wav")
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", a.voice, "-ar", "48000", "-ac", "2", wav])
        vdur = duration(wav)
        try:
            det, heard = align.transcribe(wav, lang or None, " ".join(lines))
            lang = lang or det
        except Exception as e:  # noqa: BLE001  whisper missing / model download failed: fall back to even timing
            print("whisper failed:", e, file=sys.stderr)
            heard = align.fake_words(lines, lang)
            scale = vdur / max(0.1, heard[-1]["t1"]) if heard else 1.0
            for w in heard:
                w["t0"] *= scale; w["t1"] *= scale
            fixes.append("ses taninamadi: sureler esit dagitildi")
            words = heard
        else:
            words = align.snap_to_script(heard, lines, lang)
        if not words:
            words = align.fake_words(lines, lang)
        end = max(vdur, words[-1]["t1"])
    else:
        words = align.fake_words(lines, lang)
        end = words[-1]["t1"]
    story["lang"] = lang or "en"
    total = end + rc["tail_seconds"]
    for sh in (s for l in story["lines"] for s in l["shots"]):
        sh["mood"] = sh.get("mood") or story["places"][sh["place"]].get("mood") or "day"
    shots = tlm.build_shots(story, words, total, rc)
    caps = tlm.build_captions(words, story["lang"], cc, total)
    fps = prof["fps"]
    frames = int(math.ceil(total * fps))
    timeline = {
        "fps": fps, "width": prof["width"], "height": prof["height"], "frames": frames, "lang": story["lang"], "samples": prof["samples"],
        "story": {"cast": story["cast"], "objects": story.get("objects", {}), "places": story["places"]},
        "shots": shots, "captions": caps, "caption_style": {k: v for k, v in cc.items() if not k.startswith("_") and not k.startswith("max_words") and not k.startswith("max_chars") and k != "strip_punctuation"},
    }
    save_json(os.path.join(a.workdir, "timeline.json"), timeline)
    n = max(1, min(rc["max_chunks"], int(math.ceil(frames / rc["min_frames_per_chunk"]))))
    per = int(math.ceil(frames / n))
    chunks = [{"i": i, "a": i * per, "b": min(frames, (i + 1) * per) - 1} for i in range(n) if i * per < frames]
    cuts = [round(s["t1"] - s["t0"], 3) for s in shots]
    save_json(out_prep, {
        "ok": True, "mode": a.mode, "fps": fps, "frames": frames, "seconds": round(total, 2), "lang": story["lang"], "has_voice": has_voice,
        "shots": len(shots), "shot_min": min(cuts), "shot_max": max(cuts), "chunks": chunks, "matrix": [c["i"] for c in chunks], "fixes": len(fixes), "fix_list": fixes[:20],
        "words": len(words), "script_words": sum(len(tokens(l)) for l in lines), "width": prof["width"], "height": prof["height"],
    })
    print(f"ok: {len(shots)} shots, {frames} frames, {len(chunks)} chunks, {len(fixes)} fixes")


if __name__ == "__main__":
    main()

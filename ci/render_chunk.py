"""Step 2 (runs once per chunk, in parallel on GitHub): draw one 5-second piece and encode it.

    python ci/render_chunk.py --prepared work/prepared.json --chunk 3 --out work/chunks/chunk_0003.mp4
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

import post  # noqa: E402  (engine/bounce/tools)
import grade  # noqa: E402


def draw_part(clip, part, info, dst_dir, samples):
    """Draw local frames a..b of one segment with the engine, return the sorted PNG paths."""
    out = os.path.join(dst_dir, "seg%d_%d" % (part["seg"], part["a"]))
    shutil.rmtree(out, ignore_errors=True)
    cmd = [sys.executable, os.path.join(C.ENGINE, "bounce", "run.py"), os.path.join(clip, "story.py"),
           "--fps", str(info["fps"]), "--res", info["res"], "--samples", str(samples), "--sheet-only",
           "--frames", "%d-%d" % (part["a"], part["b"]), "--out", out]
    env = dict(os.environ, SEG=str(part["seg"]))
    r = subprocess.run(cmd, env=env, capture_output=True, text=True)
    files = sorted(glob.glob(os.path.join(out, "frames", "*.png")))
    want = part["b"] - part["a"] + 1
    if len(files) < want:
        tail = (r.stdout[-600:] + r.stderr[-600:]).replace("\n", " | ")
        raise RuntimeError("segment %d frames %d-%d: got %d of %d frames (%s)" % (part["seg"], part["a"], part["b"], len(files), want, tail))
    return files[-want:]


def captions_for(info, clip):
    tm = C.load_json(os.path.join(clip, "timings.json"))
    words, times = tm["words"], tm["times"]
    caps = []
    for k, w in enumerate(words):
        t0 = times[k][0]
        t1 = times[k + 1][0] if k + 1 < len(words) else tm["duration"]
        text = w.strip('".,!?;:¿¡…“”‘’()[]').upper().replace("İ", "İ")
        text = text.replace("I", "I")
        if text:
            caps.append([t0, t1, text, "word"])
    return dict(fps=info["fps"], captions=caps, effects=[])


def render(prepared, chunk_id, out_mp4):
    info = C.load_json(prepared)
    clip = C.clip_dir(info["name"])
    ch = info["chunks"][chunk_id]
    work = os.path.join(os.path.dirname(os.path.abspath(out_mp4)), "tmp_chunk_%04d" % chunk_id)
    shutil.rmtree(work, ignore_errors=True)
    fdir = os.path.join(work, "frames")
    os.makedirs(fdir)
    pairs = []
    t0 = time.time()
    for part in ch["parts"]:
        files = None
        for attempt, samples in enumerate((info["samples"], max(4, info["samples"] // 2), 4)):
            try:
                files = draw_part(clip, part, info, work, samples)
                break
            except RuntimeError as e:
                print("attempt %d failed: %s" % (attempt + 1, e), flush=True)
        if files is None:
            raise SystemExit("chunk %d could not be drawn" % chunk_id)
        for k, f in enumerate(files):
            pairs.append((f, os.path.join(fdir, "%04d.png" % (part["g"] + k + 1))))
    grade.grade_files(pairs, "vivid")
    post.captions(fdir, captions_for(info, clip))
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(info["fps"]), "-start_number", str(ch["g0"] + 1),
                    "-i", os.path.join(fdir, "%04d.png"), "-frames:v", str(ch["g1"] - ch["g0"]),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
                    "-r", str(info["fps"]), "-g", str(info["fps"] * 5), "-bf", "2", "-an", out_mp4], check=True)
    shutil.rmtree(work, ignore_errors=True)
    n = ch["g1"] - ch["g0"]
    print("chunk %d done: %d frames in %.0fs (%.1fs per frame)" % (chunk_id, n, time.time() - t0, (time.time() - t0) / max(1, n)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepared", required=True)
    ap.add_argument("--chunk", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    render(a.prepared, a.chunk, a.out)

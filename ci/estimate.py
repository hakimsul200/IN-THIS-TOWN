"""Honest time estimate: draw 3 real frames on THIS machine, time them, and project to all chunks."""
import glob
import math
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

PARALLEL = int(os.environ.get("STUDIO_PARALLEL", "20"))
OVERHEAD = float(os.environ.get("STUDIO_OVERHEAD_SECONDS", "300"))  # install + scene load + encode per chunk


def seconds_per_frame(info, work):
    clip = C.clip_dir(info["name"])
    first = info["chunks"][0]["parts"][0]
    out = os.path.join(work, "calib")
    shutil.rmtree(out, ignore_errors=True)
    n = min(3, first["b"] - first["a"] + 1)
    cmd = [sys.executable, os.path.join(C.ENGINE, "bounce", "run.py"), os.path.join(clip, "story.py"), "--fps", str(info["fps"]),
           "--res", info["res"], "--samples", str(info["samples"]), "--sheet-only", "--frames", "%d-%d" % (first["a"], first["a"] + n - 1), "--out", out]
    subprocess.run(cmd, env=dict(os.environ, SEG=str(first["seg"])), capture_output=True)
    files = sorted(glob.glob(os.path.join(out, "frames", "*.png")), key=os.path.getmtime)
    if len(files) < 2:
        return None
    return (os.path.getmtime(files[-1]) - os.path.getmtime(files[0])) / (len(files) - 1)


def minutes(info, spf):
    per_chunk = max(c["g1"] - c["g0"] for c in info["chunks"]) * spf + OVERHEAD
    rounds = math.ceil(len(info["chunks"]) / PARALLEL)
    return (rounds * per_chunk + 240) / 60.0

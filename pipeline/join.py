"""Chunks -> one picture track, then mix the sound: voice 80 %, music 20 % (music 1.5x faster, looped, faded out)."""
import argparse
import glob
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, config  # noqa: E402


def sh(*a):
    subprocess.check_call(list(a))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepared", required=True)
    ap.add_argument("--chunks", required=True)
    ap.add_argument("--workdir", default="work")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    prep = json.load(open(a.prepared, encoding="utf-8"))
    mus = config("render.json")["music"]
    files = sorted(glob.glob(os.path.join(a.chunks, "chunk_*.mp4")))
    if len(files) != len(prep["chunks"]):
        sys.exit(f"missing chunks: {len(files)} of {len(prep['chunks'])}")
    lst = os.path.join(a.workdir, "concat.txt")
    with open(lst, "w") as f:
        for p in files:
            f.write(f"file '{os.path.abspath(p)}'\n")
    video = os.path.join(a.workdir, "video_only.mp4")
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video)
    total = prep["seconds"]
    music = os.path.join(ROOT, mus["file"])
    voice = os.path.join(a.workdir, "voice.wav")
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", video]
    fade = max(0.0, total - 1.5)
    if prep.get("has_voice") and os.path.exists(voice):
        cmd += ["-i", voice, "-stream_loop", "-1", "-i", music]
        flt = (f"[1:a]volume={mus['voice_volume']},apad=whole_dur={total:.3f}[v];"
               f"[2:a]atempo={mus['speed']},volume={mus['volume']},atrim=0:{total:.3f},afade=t=out:st={fade:.3f}:d=1.5[m];"
               "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
    else:
        cmd += ["-stream_loop", "-1", "-i", music]
        flt = f"[1:a]atempo={mus['speed']},volume={mus['volume']},atrim=0:{total:.3f},afade=t=out:st={fade:.3f}:d=1.5[a]"
    cmd += ["-filter_complex", flt, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out]
    sh(*cmd)


if __name__ == "__main__":
    main()

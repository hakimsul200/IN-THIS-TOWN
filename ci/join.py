"""Step 3: stitch the chunks in order, add the sound, write the final video (no re-encode, no quality loss).

    python ci/join.py --prepared work/prepared.json --chunks work/chunks --music assets/music/roblox-story-bg.mp3 --out work/final.mp4
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import mixaudio  # noqa: E402


def probe_duration(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def join(prepared, chunk_dir, music, out):
    info = C.load_json(prepared)
    clip = C.clip_dir(info["name"])
    names = ["chunk_%04d.mp4" % c["id"] for c in info["chunks"]]
    missing = [n for n in names if not os.path.exists(os.path.join(chunk_dir, n))]
    if missing:
        raise SystemExit("missing chunks: " + ", ".join(missing))
    lst = os.path.join(chunk_dir, "list.txt")
    with open(lst, "w") as f:
        for n in names:
            f.write("file '%s'\n" % os.path.abspath(os.path.join(chunk_dir, n)))
    silent = os.path.join(chunk_dir, "silent.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    vdur = probe_duration(silent)
    audio = os.path.join(chunk_dir, "final_audio.m4a")
    mixaudio.mix(os.path.join(clip, "audio", "vo.wav"), music, vdur, audio)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", audio, "-map", "0:v", "-map", "1:a", "-c", "copy",
                    "-movflags", "+faststart", "-shortest", out], check=True)
    print("final video: %s  %.2fs  %d chunks" % (out, probe_duration(out), len(names)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--prepared", required=True)
    ap.add_argument("--chunks", required=True)
    ap.add_argument("--music", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    join(a.prepared, a.chunks, a.music, a.out)

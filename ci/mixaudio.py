"""Final sound: the narrator at 80 %, the music bed at 20 %. Nothing else (no sound effects unless STUDIO_SFX=1).

    python ci/mixaudio.py --voice vo.wav --music assets/music/roblox-story-bg.mp3 --duration 160.5 --out final.m4a

* the voice is not sped up, not shortened, not tightened
* the music plays 1.5x faster; if it is shorter than the video it starts again from the beginning
* both are levelled to the same loudness first, so "80 / 20" really is a mix of 80 % voice and 20 % music
"""
import argparse
import subprocess


def mix(voice, music, duration, out, speed=1.5, voice_share=0.8, music_share=0.2):
    d = "%.3f" % duration
    fc = (
        "[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,"
        "apad=whole_dur=%s,atrim=0:%s,volume=%.3f[v];"
        "[1:a]atempo=%s,aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5:LRA=11,"
        "atrim=0:%s,asetpts=N/SR/TB,volume=%.3f[m];"
        "[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97[o]"
    ) % (d, d, voice_share, speed, d, music_share)
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", voice, "-stream_loop", "-1", "-i", music, "-filter_complex", fc,
           "-map", "[o]", "-t", d, "-c:a", "aac", "-b:a", "192k", out]
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", required=True)
    ap.add_argument("--music", required=True)
    ap.add_argument("--duration", type=float, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--speed", type=float, default=1.5)
    a = ap.parse_args()
    mix(a.voice, a.music, a.duration, a.out, a.speed)

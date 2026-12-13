"""Shared paths and settings for the Studio pipeline."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ENGINE = os.environ.get("STUDIO_ENGINE", os.path.join(ROOT, "engine"))
CLIPS = os.path.join(ENGINE, "bounce", "clips")
FPS = int(os.environ.get("STUDIO_FPS", "30"))
RES = os.environ.get("STUDIO_RES", "1080x1920")
SAMPLES = int(os.environ.get("STUDIO_SAMPLES", "12"))
CHUNK_SECONDS = float(os.environ.get("STUDIO_CHUNK_SECONDS", "5"))
os.environ.setdefault("STUDIO_FPS", str(FPS))
for sub in ("core", "moves", "camera", "tools"):
    p = os.path.join(ENGINE, "bounce", sub)
    if p not in sys.path:
        sys.path.insert(0, p)


def clip_dir(name="job"):
    return os.path.join(CLIPS, name)


def load_json(p):
    with open(p, encoding="utf8") as f:
        return json.load(f)


def save_json(p, d):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "w", encoding="utf8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

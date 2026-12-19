"""Small shared helpers: paths, config, json, ffprobe, Turkish-aware upper-casing."""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_json(path, default=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save_json(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def config(name):
    return load_json(os.path.join(ROOT, "studio", "config", name), {})


def duration(path):
    """seconds, via ffprobe (0.0 when it cannot be read)"""
    try:
        out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], text=True).strip()
        return float(out)
    except (subprocess.SubprocessError, ValueError, OSError):
        return 0.0


def upper(text, lang):
    """all-caps in the language's own rules (Turkish/Azeri i -> İ, ı -> I); scripts without case stay as they are"""
    if (lang or "").lower()[:2] in ("tr", "az"):
        text = text.replace("i", "İ").replace("ı", "I")
    return text.upper()


_WORD = re.compile(r"[\w'’\-]+", re.UNICODE)
_WORDP = re.compile(r"[\w'’\-]+[.,!?…:;]*", re.UNICODE)


def tokens(text):
    """words of a text, punctuation removed"""
    return _WORD.findall(text)


def tokens_p(text):
    """words with the punctuation that follows them kept on the end ('night,' 'down.')"""
    return _WORDP.findall(text)


def norm(word, lang=""):
    w = word.strip("'’-").replace("İ", "i").replace("I", "ı" if (lang or "")[:2] in ("tr", "az") else "i")
    return w.casefold()

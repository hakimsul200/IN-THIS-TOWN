"""Voice -> word times. The caption text is what is SPOKEN; script spelling is used where the heard word matches it.

transcribe()   : faster-whisper (multilingual, word timestamps), prompted with the script so names and spelling come out right
fake_words()   : no voice (the /test command): words spread evenly
snap_to_script(): map heard words onto the script words, tag each heard word with its script line
"""
import difflib
import os

from common import norm, tokens, tokens_p


def transcribe(path, lang_hint=None, prompt=""):
    from faster_whisper import WhisperModel  # imported late: only the render jobs need it

    size = os.environ.get("STUDIO_WHISPER", "medium")
    model = WhisperModel(size, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 2)
    segs, info = model.transcribe(path, language=lang_hint or None, word_timestamps=True, beam_size=5, vad_filter=False, initial_prompt=prompt[:900] or None, condition_on_previous_text=False)
    words = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if t:
                words.append({"w": t, "t0": float(w.start), "t1": float(w.end)})
    return info.language, words


def fake_words(lines, lang):
    """evenly spread: ~2.7 words/s, a short pause after each line"""
    wps = 2.4 if (lang or "")[:2] in ("tr", "ar", "ru") else 2.8
    t = 0.0
    out = []
    for li, text in enumerate(lines):
        for wp in tokens_p(text):
            w = wp.rstrip(".,!?…:;")
            d = max(0.18, len(w) / 14.0 + 0.1) / (wps / 2.8)
            out.append({"w": w, "p": wp[len(w):], "t0": t, "t1": t + d * 0.9, "line": li})
            t += d
        t += 0.25
    return out


def _sim(a, b):
    return difflib.SequenceMatcher(None, a, b).ratio()


def snap_to_script(heard, lines, lang):
    """-> heard words with 'w' (display spelling) and 'line' (script line index)"""
    script = []
    punct = []
    for li, text in enumerate(lines):
        for wp in tokens_p(text):
            w = wp.rstrip(".,!?…:;")
            script.append((li, w))
            punct.append(wp[len(w):])
    ns = [norm(w, lang) for _, w in script]
    nh = [norm(h["w"], lang) for h in heard]
    sm = difflib.SequenceMatcher(None, ns, nh, autojunk=False)
    out = [dict(h) for h in heard]
    line_of = [None] * len(out)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                out[j1 + k]["w"] = script[i1 + k][1]
                out[j1 + k]["p"] = punct[i1 + k]
                line_of[j1 + k] = script[i1 + k][0]
        elif op == "replace":
            n = min(i2 - i1, j2 - j1)
            for k in range(n):
                if _sim(ns[i1 + k], nh[j1 + k]) >= 0.55:
                    out[j1 + k]["w"] = script[i1 + k][1]
                    out[j1 + k]["p"] = punct[i1 + k]
                line_of[j1 + k] = script[i1 + k][0]
            for k in range(n, j2 - j1):  # extra heard words stay as heard
                line_of[j1 + k] = script[min(i2 - 1, len(script) - 1)][0] if script else 0
        elif op == "insert":
            ref = script[min(i1, len(script) - 1)][0] if script else 0
            for k in range(j2 - j1):
                line_of[j1 + k] = ref
    # fill gaps: monotonic lines
    last = 0
    for k in range(len(out)):
        if line_of[k] is None:
            line_of[k] = last
        last = max(last, line_of[k])
        out[k]["line"] = last
    return out

"""Language-agnostic word timing for a voice recording (works for Turkish and English).

align(audio_path, script_text) -> {"words": [...], "times": [[start, end], ...], "duration": seconds}

No speech model is needed. The recording is cut into speech and pauses by loudness; the script words are
then spread over the *speech* time only (heavier words get more time), and every sentence end is snapped to the
nearest real pause. Pauses therefore land exactly where the narrator paused.
"""
import re
import subprocess
import numpy as np

SR = 16000
HOP = 160  # 10 ms
VOWELS = set("aeiouyıöüâêîûôáéíóúàèìòùäëïAEIOUYIÖÜİ")


def load_mono(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def speech_mask(x, sr=SR):
    n = len(x) // HOP
    if n == 0:
        return np.zeros(0, bool)
    fr = x[: n * HOP].reshape(n, HOP)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-7)
    floor, top = np.percentile(db, 10), np.percentile(db, 95)
    thr = floor + max(6.0, 0.30 * (top - floor))
    m = db > thr
    # close gaps shorter than 80 ms, drop blips shorter than 60 ms
    def runs(mask, val):
        i, out = 0, []
        while i < len(mask):
            if mask[i] == val:
                j = i
                while j < len(mask) and mask[j] == val:
                    j += 1
                out.append((i, j))
                i = j
            else:
                i += 1
        return out
    for a, b in runs(m, False):
        if b - a < 8 and a > 0 and b < len(m):
            m[a:b] = True
    for a, b in runs(m, True):
        if b - a < 6:
            m[a:b] = False
    return m


def syllables(word):
    w = re.sub(r"[^\w]", "", word, flags=re.U)
    groups = re.findall(r"[aeiouyıöüâêîûôáéíóúàèìòùäëïAEIOUYIÖÜİ]+", w)
    n = len(groups)
    if n == 0:
        return 1.0 if w else 0.0
    # English silent final e
    if re.search(r"[^aeiouy]e$", w.lower()) and n > 1 and not w.lower().endswith(("le", "ee")):
        n -= 1
    return float(max(1, n))


def weight(word):
    w = re.sub(r"[^\w]", "", word, flags=re.U)
    return syllables(word) + 0.10 * max(0, len(w) - 3) + 0.25


def split_sentences(text):
    text = re.sub(r"\s+", " ", text.strip())
    parts = re.split(r"(?<=[.!?…])\s+", text)
    return [p for p in parts if p.strip()]


def align(audio_path, script_text):
    x = load_mono(audio_path)
    dur = len(x) / SR
    m = speech_mask(x)
    sents = [s.split() for s in split_sentences(script_text)]
    words = [w for s in sents for w in s]
    if not words:
        return {"words": [], "times": [], "duration": dur}
    n = len(m)
    cs = np.concatenate([[0.0], np.cumsum(m.astype(np.float64))]) * (HOP / SR)  # speech seconds up to frame i
    total_speech = cs[-1]
    if total_speech < 0.2:  # silence: spread evenly
        step = dur / len(words)
        return {"words": words, "times": [[i * step, (i + 1) * step] for i in range(len(words))], "duration": dur}

    def t_of_speech(s):  # speech-seconds -> clock seconds
        s = min(max(s, 0.0), total_speech)
        i = int(np.searchsorted(cs, s, side="left"))
        i = min(max(i, 0), n)
        return i * HOP / SR

    def t_start(s):  # speech-seconds -> clock seconds of the first speech frame at/after that point
        s = min(max(s, 0.0), total_speech)
        i = int(np.searchsorted(cs, s, side="right")) - 1
        return min(max(i, 0), n) * HOP / SR

    # pauses: runs of non-speech between speech, at least 0.25 s
    pauses = []
    i = 0
    first = int(np.argmax(m)) if m.any() else 0
    last = n - int(np.argmax(m[::-1]))
    i = first
    while i < last:
        if not m[i]:
            j = i
            while j < last and not m[j]:
                j += 1
            if (j - i) * HOP / SR >= 0.25:
                pauses.append((i * HOP / SR, j * HOP / SR))
            i = j
        else:
            i += 1
    w_all = [weight(w) for w in words]
    tw = sum(w_all)
    # predicted sentence boundaries in speech-seconds, snapped to real pauses
    bounds, acc = [0], 0
    for s in sents:
        acc += len(s)
        bounds.append(acc)
    sent_end_speech = []  # speech-seconds at the end of each sentence
    cum = 0.0
    snapped = []
    used = set()
    for k, s in enumerate(sents[:-1]):
        cum += sum(w_all[bounds[k]:bounds[k + 1]])
        pred = cum / tw * total_speech
        pred_clock = t_of_speech(pred)
        best, bi = None, None
        for pi, (a, b) in enumerate(pauses):
            if pi in used:
                continue
            c = (a + b) / 2
            d = abs(c - pred_clock)
            if d < 1.6 and (best is None or d < best):
                best, bi = d, pi
        if bi is not None:
            used.add(bi)
            a, b = pauses[bi]
            snapped.append(float(cs[int(((a + b) / 2) / (HOP / SR))]))
        else:
            snapped.append(pred)
    # keep boundaries ordered
    for k in range(1, len(snapped)):
        snapped[k] = max(snapped[k], snapped[k - 1] + 0.05)
    edges = [0.0] + snapped + [total_speech]
    # candidate word boundaries: clear energy dips inside speech (clock seconds)
    fr = x[: n * HOP].reshape(n, HOP)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-7)
    sm = np.convolve(db, np.ones(5) / 5, "same")
    dips = []
    for i in range(3, n - 3):
        if m[i] and sm[i] <= sm[i - 3:i + 4].min() + 1e-9:
            win = sm[max(0, i - 15):i + 16]
            if sm[i] < np.percentile(win, 60) - 2.5:
                dips.append(i * HOP / SR)
    dips = np.array(dips) if dips else np.zeros(0)
    times = []
    for k, s in enumerate(sents):
        ws = w_all[bounds[k]:bounds[k + 1]]
        a, b = edges[k], edges[k + 1]
        tot = sum(ws)
        # expected boundaries (speech-seconds -> clock), snapped to the nearest dip within 150 ms, keeping order
        cuts, c = [], a
        for wv in ws[:-1]:
            c += (b - a) * wv / tot
            cuts.append(t_of_speech(c))
        prev = t_start(a)
        end_clock = t_of_speech(b)
        snapped_cuts = []
        for ct in cuts:
            if len(dips):
                j = int(np.argmin(np.abs(dips - ct)))
                if abs(dips[j] - ct) <= 0.15 and dips[j] > prev + 0.06:
                    ct = float(dips[j])
            ct = max(ct, prev + 0.06)
            snapped_cuts.append(ct)
            prev = ct
        starts = [t_start(a)] + snapped_cuts
        ends = snapped_cuts + [end_clock]
        for st_, en_ in zip(starts, ends):
            times.append([st_, max(en_, st_ + 0.05)])
    # a word starts where it starts: make each end = next start inside a sentence, keep gaps at sentence ends
    for k in range(len(times) - 1):
        if times[k + 1][0] - times[k][1] < 0.12:
            times[k][1] = times[k + 1][0]
    return {"words": words, "times": [[round(a, 3), round(b, 3)] for a, b in times], "duration": round(dur, 3)}

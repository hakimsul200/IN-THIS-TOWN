"""Words + story -> shots (0.5-1.0 s each, cut exactly on the spoken word of an `on` cue) + captions."""
import copy
import math

from common import norm, upper

SIZE_ORDER = ["establishing", "wide", "full", "medium", "close", "extreme_close"]
VARIANTS = [
    {},
    {"angle": "left", "move": "orbit_right"},
    {"size": "closer", "move": "push"},
    {"angle": "right", "move": "pull"},
    {"angle": "high", "move": "drift"},
    {"size": "closer", "angle": "left", "move": "pan_right"},
    {"angle": "low", "move": "push"},
    {"size": "wider", "angle": "right", "move": "orbit_left"},
]


def _size(cur, how):
    i = SIZE_ORDER.index(cur) if cur in SIZE_ORDER else 3
    i = min(len(SIZE_ORDER) - 1, i + 1) if how == "closer" else max(0, i - 1) if how == "wider" else i
    return SIZE_ORDER[i]


def variant(shot, k):
    s = copy.deepcopy(shot)
    v = VARIANTS[k % len(VARIANTS)]
    cam = s["cam"]
    if "size" in v:
        cam["size"] = _size(cam.get("size", "medium"), v["size"])
    for key in ("angle", "move"):
        if key in v:
            cam[key] = v[key]
    return s


def _pt(p):
    return (p[0], p[1]) if len(p) == 2 else (p[0], p[2])


def _lerp(a, b, u):
    return [a[i] + (b[i] - a[i]) * u for i in range(len(a))]


def slice_shot(shot, f0, f1, dur):
    """the part [f0,f1] of a shot: moving actors/objects continue where the previous slice ended"""
    s = copy.deepcopy(shot)
    for aid, a in s.get("actors", {}).items():
        at = a.get("at", [0, 0])
        act = a.get("act") or ("walk" if a.get("to") else "idle")
        to = a.get("to")
        if to is None and act in ("walk", "run", "sneak", "skip"):
            sp = {"run": 3.6, "sneak": 0.7}.get(act, 1.5)
            yaw = math.radians(a["face"]) if isinstance(a.get("face"), (int, float)) else 0.0
            x, z = _pt(at)
            to = [x + math.sin(yaw) * sp * dur, z + math.cos(yaw) * sp * dur]
        if to is not None:
            # keep y of 3-vectors out of it: actors walk on the ground
            fa = _pt(at); ft = _pt(to)
            a["at"] = [fa[0] + (ft[0] - fa[0]) * f0, fa[1] + (ft[1] - fa[1]) * f0]
            a["to"] = [fa[0] + (ft[0] - fa[0]) * f1, fa[1] + (ft[1] - fa[1]) * f1]
            if "face" not in a:
                a["face"] = "toward"
    for o in s.get("objects", []):
        if o.get("to") is not None:
            at = o.get("at", [0, 0]); to = o["to"]
            if len(at) != len(to):
                at = at if len(at) == 3 else [at[0], 0, at[1]]; to = to if len(to) == 3 else [to[0], 0, to[1]]
            o["at"] = _lerp(at, to, f0); o["to"] = _lerp(at, to, f1)
    return s


def find_word(words, stem, lang):
    """index of the first spoken word that starts with `stem` (case-folded)"""
    st = norm(stem, lang)
    if len(st) < 2:
        return None
    for i, w in enumerate(words):
        if norm(w["w"], lang).startswith(st):
            return i
    return None


def _auto_cues(line, words, story, lang):
    """every object whose word is spoken in this line must be on screen at that word"""
    objs = story.get("objects", {})
    shots = line["shots"]
    for oid, o in objs.items():
        for stem in o.get("words", []):
            wi = find_word(words, stem, lang)
            if wi is None:
                continue
            if any(sh.get("on") and norm(sh["on"], lang)[:3] == norm(words[wi]["w"], lang)[:3] for sh in shots):
                break
            if any(sh.get("cam", {}).get("focus") == f"obj:{oid}" for sh in shots):
                break
            base = copy.deepcopy(shots[min(len(shots) - 1, int(wi / max(1, len(words)) * len(shots)))])
            base["on"] = words[wi]["w"]
            base["cam"] = {"focus": f"obj:{oid}", "size": "close", "move": "push", "angle": "front"}
            if not any(x.get("id") == oid for x in base.get("objects", [])):
                a0 = next(iter(base.get("actors", {}).values()), {})
                x, z = _pt(a0.get("at", [0, 0]))
                top = max((p.get("pos", [0, 0, 0])[1] if len(p.get("pos", [0, 0, 0])) == 3 else 0) + (p["size"][-1] if p.get("shape") in ("cylinder", "cone") else p["size"][min(1, len(p["size"]) - 1)]) for p in o["parts"])
                if top > 0.7:  # big things (drum kit, guitar) stand on the ground beside the actor; small ones float at hand height
                    base.setdefault("objects", []).append({"id": oid, "at": [x + 1.3, 0, z + 0.2]})
                else:
                    base.setdefault("objects", []).append({"id": oid, "at": [x + 0.45, 1.3, z + 0.3]})
            base["_auto"] = True
            shots.append(base)
            break
    return line


def build_shots(story, words, total, cfg):
    """every line -> its authored shots placed in time (anchored ones on their spoken word), each cut into 0.5-1.0 s pieces"""
    lang = story.get("lang", "")
    mn, mx = cfg["shot_min_seconds"], cfg["shot_max_seconds"]
    nlines = len(story["lines"])
    starts = [None] * nlines
    for w in words:
        if starts[w["line"]] is None:
            starts[w["line"]] = w["t0"]
    prev = 0.0
    for i in range(nlines):  # a line that was not heard: put it between its neighbours
        if starts[i] is None:
            nxt = next((starts[j] for j in range(i + 1, nlines) if starts[j] is not None), total)
            starts[i] = prev + (nxt - prev) * 0.5
        prev = starts[i]
    starts[0] = 0.0
    out = []
    for li, line in enumerate(story["lines"]):
        t0 = starts[li]
        t1 = starts[li + 1] if li + 1 < nlines else total
        span = max(0.05, t1 - t0)
        lw = [w for w in words if w["line"] == li]
        shots = _auto_cues(copy.deepcopy(line), lw, story, lang)["shots"]
        anchor = {}
        for idx, sh in enumerate(shots):
            if sh.get("on"):
                wi = find_word(lw, sh["on"], lang)
                if wi is not None:
                    anchor[idx] = max(t0, lw[wi]["t0"] - 0.04)
        # too many authored shots for this span: drop un-anchored ones evenly
        room = max(1, int(span / mn))
        seq = list(range(len(shots)))
        if len(seq) > room:
            free = [i for i in seq if i not in anchor]
            need = max(0, room - len(anchor))
            keep = {free[int(k * len(free) / need)] for k in range(need)} if need else set()
            seq = [i for i in seq if i in anchor or i in keep]
        # start time of each kept shot: anchors fixed (monotonic), the rest evenly in between
        st = [anchor.get(i) for i in seq]
        last = t0
        for k, t in enumerate(st):
            if t is not None:
                st[k] = max(t, last); last = st[k]
        st[0] = t0 if st[0] is None else min(st[0], t0) if st[0] <= t0 + 1e-6 else st[0]
        if st[0] > t0 + 1e-6:  # first shot anchored late: the line opens on that shot's predecessor view
            st[0] = t0
        known = [k for k, t in enumerate(st) if t is not None] + [len(st)]
        for k0, k1 in zip(known[:-1], known[1:]):
            ta = st[k0]; tb = st[k1] if k1 < len(st) else t1
            for q in range(k0 + 1, k1):
                st[q] = ta + (tb - ta) * (q - k0) / (k1 - k0)
        # drop a shot that would last under 0.4 s (an un-anchored one first); its time goes to the neighbour
        changed = True
        while changed and len(seq) > 1:
            changed = False
            bnd = st + [t1]
            for k in range(len(seq)):
                if bnd[k + 1] - bnd[k] < 0.4:
                    cand = k if seq[k] not in anchor else (k + 1 if k + 1 < len(seq) and seq[k + 1] not in anchor else None)
                    if cand is None:
                        continue
                    del seq[cand]; del st[cand]
                    if cand == 0:
                        st[0] = t0
                    changed = True
                    break
        bounds = st + [t1]
        for k, si_ in enumerate(seq):
            a_, b_ = bounds[k], max(bounds[k + 1], bounds[k] + 0.05)
            m = max(1, math.ceil((b_ - a_) / mx - 1e-6))
            for q in range(m):
                piece = slice_shot(shots[si_], q / m, (q + 1) / m, b_ - a_) if m > 1 else copy.deepcopy(shots[si_])
                if q:
                    piece = variant(piece, q)
                piece["t0"] = a_ + (b_ - a_) * q / m
                piece["t1"] = a_ + (b_ - a_) * (q + 1) / m
                piece["line"] = li
                out.append(piece)
    out.sort(key=lambda s: s["t0"])
    for i, s in enumerate(out):
        s["t1"] = out[i + 1]["t0"] if i + 1 < len(out) else total
        s["id"] = f"s{i}"
        s["mood"] = s.get("mood") or "day"
    return [s for s in out if s["t1"] - s["t0"] > 0.02]


def build_captions(words, lang, cap, total):
    mw, mc = int(cap.get("max_words_per_caption", 3)), int(cap.get("max_chars_per_caption", 24))
    strip = cap.get("strip_punctuation", True)
    groups, cur = [], []

    def clean(t):
        return t.strip(".,!?…:;\"“”()[]«»—–") if strip else t

    for w in words:
        txt = clean(w["w"])
        if not txt:
            continue
        cur_chars = sum(len(c["w"]) + 1 for c in cur)
        if cur and (len(cur) >= mw or cur_chars + len(txt) > mc or w["t0"] - cur[-1]["t1"] > 0.45 or w.get("line") != cur[-1].get("line")):
            groups.append(cur); cur = []
        cur.append({**w, "w": txt})
        if (w.get("p") or w["w"][-1:]) and (w.get("p") or w["w"][-1:])[-1] in ".!?…:;,":
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    caps = []
    for i, g in enumerate(groups):
        t0 = g[0]["t0"]
        t1 = groups[i + 1][0]["t0"] if i + 1 < len(groups) else g[-1]["t1"] + 0.25
        t1 = min(t1, g[-1]["t1"] + 0.6)  # do not hang over a long pause
        t1 = max(t1, t0 + 0.12)
        text = " ".join(x["w"] for x in g)
        caps.append({"t0": round(t0, 3), "t1": round(t1, 3), "text": upper(text, lang) if cap.get("uppercase", True) else text})
    return caps

"""story.json -> a plan the engine can always draw.

The engine reads a plan (cast, beats with text / set / place / do). This module never crashes on a bad file:
it repairs what it can (unknown set, unknown avatar, unknown prop, unknown verb, missing fields) and records every
repair in a list so the bot can tell the user. A file that is not a story at all returns a clear fatal message.
"""
import difflib
import json
import os
import re

from common import ENGINE

VERBS = set("""walk run scurry carry fall fall_back drop sink pop slide backwards get_up help_up jump hop pose look nod
shock wave point face turn alive hide show sfx hold sit stand lie sleep eat ride give""".split())
ITEM_KEYS = ("item", "hold", "prop", "on")


def _avatars():
    d = os.path.join(ENGINE, "assets", "avatars_classic")
    return sorted(x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x))) if os.path.isdir(d) else []


def _sets():
    import setinfo
    return sorted(setinfo.SETS)


def _props():
    import propinfo
    names = set(propinfo.PROPS) | set(getattr(propinfo, "SEATS", {})) | set(getattr(propinfo, "SURFACES", {}))
    return names


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def load(src):
    """src: a path or an already parsed object -> (plan, repairs, fatal)"""
    rep = []
    try:
        data = json.load(open(src, encoding="utf-8-sig")) if isinstance(src, str) else src
    except Exception as e:
        return None, rep, "story.json is not valid JSON (%s)" % str(e)[:120]
    if isinstance(data, list):
        data = {"beats": data}
    if not isinstance(data, dict):
        return None, rep, "story.json must be an object with a \"beats\" list"
    beats = data.get("beats") or data.get("scenes") or data.get("segments")
    if not isinstance(beats, list) or not beats:
        return None, rep, "story.json has no \"beats\" list (see STORY_JSON.md in the repo)"
    avatars, sets, props = _avatars(), _sets(), _props()
    cast = data.get("cast") if isinstance(data.get("cast"), dict) else {}
    cast = {str(k): str(v) for k, v in cast.items()}
    for role, av in list(cast.items()):
        if av not in avatars and avatars:
            pick = (difflib.get_close_matches(av, avatars, 1, 0.6) or [avatars[sum(map(ord, role)) % len(avatars)]])[0]
            rep.append("cast %r: avatar %r does not exist, using %r" % (role, av, pick))
            cast[role] = pick
    out = []
    for i, b in enumerate(beats):
        if not isinstance(b, dict):
            rep.append("beat %d is not an object: skipped" % i)
            continue
        text = b.get("text") or b.get("line") or b.get("narration") or ""
        text = re.sub(r"\s+", " ", str(text)).strip()
        if not text:
            rep.append("beat %d has no text: skipped" % i)
            continue
        nb = {"text": text}
        st = str(b.get("set") or "baseplate")
        if st not in sets:
            base = st.replace("_night", "")
            pick = base if base in sets else (difflib.get_close_matches(st, sets, 1, 0.5) or ["baseplate"])[0]
            rep.append("beat %d: set %r does not exist, using %r" % (i, st, pick))
            st = pick
        nb["set"] = st
        place = b.get("place") if isinstance(b.get("place"), dict) else {}
        np_ = {}
        for who, xy in place.items():
            if not isinstance(who, str):
                continue
            if not (isinstance(xy, list) and len(xy) >= 2 and all(_num(v) for v in xy[:3])):
                rep.append("beat %d: bad place for %r, ignored" % (i, who))
                continue
            if who not in cast:
                cast[who] = avatars[sum(map(ord, who)) % len(avatars)] if avatars else "red"
                rep.append("beat %d: %r was not in cast, added with avatar %r" % (i, who, cast[who]))
            np_[who] = [float(v) for v in xy[:3]] + ([0.0] if len(xy) == 2 else [])
            np_[who] = np_[who][:3]
        nb["place"] = np_
        acts = []
        for a in (b.get("do") if isinstance(b.get("do"), list) else []):
            if not isinstance(a, dict) or "do" not in a:
                rep.append("beat %d: an action without a verb was dropped" % i)
                continue
            verb = str(a["do"])
            if verb not in VERBS:
                near = difflib.get_close_matches(verb, sorted(VERBS), 1, 0.75)
                if near:
                    rep.append("beat %d: verb %r changed to %r" % (i, verb, near[0]))
                    a = dict(a, do=near[0])
                    verb = near[0]
                else:
                    rep.append("beat %d: verb %r is unknown, action dropped" % (i, verb))
                    continue
            if verb == "sfx" and os.environ.get("STUDIO_SFX", "0") != "1":
                continue
            who = a.get("who")
            if who is not None and not isinstance(who, str):
                rep.append("beat %d: an action with an invalid 'who' was dropped" % i)
                continue
            if who is not None and who not in cast:
                cast[who] = avatars[sum(map(ord, str(who))) % len(avatars)] if avatars else "red"
                rep.append("beat %d: %r was not in cast, added with avatar %r" % (i, who, cast[who]))
            bad = False
            for k in ITEM_KEYS:
                if k in a and isinstance(a[k], str) and a[k] not in props and k != "on":
                    near = difflib.get_close_matches(a[k], sorted(props), 1, 0.7)
                    if near:
                        rep.append("beat %d: prop %r changed to %r" % (i, a[k], near[0]))
                        a = dict(a, **{k: near[0]})
                    else:
                        rep.append("beat %d: prop %r does not exist, action %r dropped" % (i, a[k], verb))
                        bad = True
            if bad:
                continue
            acts.append(a)
        nb["do"] = acts
        for k in ("shots", "life", "bus", "look"):
            if k in b:
                nb[k] = b[k]
        if os.environ.get("STUDIO_SFX", "0") == "1" and "sfx" in b:
            nb["sfx"] = b["sfx"]
        out.append(nb)
    if not out:
        return None, rep, "story.json has no usable beats"
    return {"cast": cast, "beats": out}, rep, None


def script_text(plan):
    return " ".join(b["text"] for b in plan["beats"])


if __name__ == "__main__":
    import sys
    p, r, f = load(sys.argv[1])
    print(f or "OK", *r, sep="\n")

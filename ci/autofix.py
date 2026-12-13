"""Fix what the engine's own staging check measures, automatically, before drawing.

BACK     an actor's face is turned away from the lens -> turn that actor toward the camera (tries both directions)
overlap  two bodies in the same spot -> move the second one aside
Every change is recorded. The loop stops after a few rounds, so a stubborn beat never blocks the render.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

import shot_check  # noqa: E402  (engine/bounce/tools)


def _measure(st):
    out = []
    for i in range(len(st.SEGMENTS)):
        os.environ["SEG"] = str(i)
        S = st.build(i)
        for m in shot_check.check(S):
            out.append((i, m))
        for t, x, y, ov in S.collisions():
            out.append((i, "bodies overlap: %s + %s at %.2fs (%.2f studs)" % (x, y, t, ov)))
    return out


def fix(plan, load_story, report, rounds=4):
    """load_story(plan) -> story module for this plan (writes plan.json). Returns the number of problems left."""
    flips = {}
    st = load_story(plan)
    left = []
    for r in range(rounds):
        left = _measure(st)
        changed = False
        for i, m in left:
            b = plan["beats"][i]
            mb = re.search(r"BACK: (\S+) faces (\d+) deg", m)
            if mb:
                who, ang = mb.group(1), int(mb.group(2))
                pl = b.setdefault("place", {})
                if who in pl:
                    key = (i, who)
                    sign = -1 if flips.get(key, 0) % 2 == 0 else 1       # first guess one way, then the other way
                    flips[key] = flips.get(key, 0) + 1
                    pl[who][2] = (pl[who][2] + sign * ang + 180) % 360 - 180
                    changed = True
                    if r == 0:
                        report.append("beat %d: %s turned toward the camera (face was %d deg away)" % (i, who, ang))
                continue
            mk = re.search(r"BLOCK: (\S+) stands between", m)
            if mk:
                who = mk.group(1)
                pl = b.setdefault("place", {})
                if who in pl:
                    pl[who][0] = max(-19.0, min(19.0, pl[who][0] + (5.0 if pl[who][0] <= 0 else -5.0)))
                    pl[who][1] = min(7.0, pl[who][1] + 2.0)
                    changed = True
                    if r == 0:
                        report.append("beat %d: %s moved out of the way of the lens" % (i, who))
                continue
            mo = re.match(r"bodies overlap: (\S+) \+ (\S+) at", m)
            if mo:
                who = mo.group(2)
                pl = b.setdefault("place", {})
                if who in pl:
                    pl[who][0] = max(-19.0, min(19.0, pl[who][0] + (3.5 if pl[who][0] <= 0 else -3.5)))
                    changed = True
                    if r == 0:
                        report.append("beat %d: %s moved aside (bodies overlapped)" % (i, who))
        if not changed:
            break
        st = load_story(plan)
    return sum(1 for _, m in left if ("BACK" in m or "BLOCK" in m or m.startswith("bodies overlap"))), st

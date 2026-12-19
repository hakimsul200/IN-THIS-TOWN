"""Check story.json before any drawing starts. Fixes what can be fixed safely, reports the rest.

check(story) -> (story, fixes, errors). `fixes` are small repairs done automatically (the render goes on);
`errors` stop the render and are sent to Telegram so the story can be corrected.
"""
import copy
import re

PARTS = {
    "patch", "disc", "house", "building", "tree", "bush", "flower", "rock", "mountain", "hill", "cactus", "lamp", "mailbox", "hydrant", "fence",
    "bench", "bin", "car", "sign", "tent", "campfire", "snowman", "umbrella", "balloon", "bed", "table", "chair", "wall", "window", "light",
    "box", "sphere", "cylinder", "cone",
}
ACTS = {"idle", "walk", "run", "sneak", "skip", "wave", "cheer", "jump", "sit", "sleep", "lie", "point", "bend", "shock", "sad", "think", "clap", "dance", "fall", "hold", "play", "drum", "hug", "shrug", "hide", "kneel"}
ACT_ALIAS = {"stand": "idle", "talk": "idle", "look": "idle", "smile": "idle", "laugh": "cheer", "cry": "sad", "sleeping": "sleep", "run_to": "run", "walk_to": "walk", "jump_up": "jump", "kneel_down": "kneel", "pick": "bend", "pickup": "bend", "pick_up": "bend", "guitar": "play", "drums": "drum", "dancing": "dance", "sitting": "sit", "lying": "lie", "pointing": "point", "waving": "wave"}
EMOS = {"happy", "shock", "sad", "joy", "sly", "love", "curious"}
EMO_ALIAS = {"angry": "sly", "scared": "shock", "surprised": "shock", "excited": "joy", "laugh": "joy", "smile": "happy", "cry": "sad", "worried": "curious", "shy": "love", "proud": "joy", "neutral": "happy", "sleepy": "happy"}
MOODS = {"day", "golden", "dusk", "night", "cold", "lamp"}
SIZES = {"extreme_close", "close", "medium", "full", "wide", "establishing"}
MOVES = {"push", "pull", "orbit_left", "orbit_right", "pan_left", "pan_right", "rise", "fall", "drift", "handheld"}
ANGLES = {"front", "left", "right", "side", "back", "over_shoulder", "low", "high", "top"}
HAIR = {"shaggy", "puffs", "antennae", "antenna1"}
PRINTS = {"bolt", "heart", "ring", "star", "bow"}
CHEEKS = {"freckles", "blush", "none"}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
LOOK_COLORS = ["skin", "shirt", "pants", "shoes", "sole", "hair", "accent"]


def check(story):
    s = copy.deepcopy(story)
    fixes, errors = [], []
    if not isinstance(s, dict):
        return s, fixes, ["story.json bir JSON nesnesi olmali"]
    for key in ("cast", "places", "lines"):
        if key not in s:
            errors.append(f'"{key}" bolumu yok')
    if errors:
        return s, fixes, errors
    s.setdefault("objects", {})
    cast, places, objs = s["cast"], s["places"], s["objects"]

    # ---- cast
    for cid, c in cast.items():
        look = c.get("look")
        if not isinstance(look, dict):
            errors.append(f'karakter "{cid}": look yok')
            continue
        for k in LOOK_COLORS:
            if not HEX.match(str(look.get(k, ""))):
                look[k] = {"skin": "#e4a878", "shirt": "#3a86ff", "pants": "#222831", "shoes": "#f4f4f2", "sole": "#e8402a", "hair": "#4a2a14", "accent": "#ffd166"}[k]
                fixes.append(f'"{cid}".look.{k} duzeltildi')
        if look.get("hairStyle") not in HAIR:
            look["hairStyle"] = "shaggy"; fixes.append(f'"{cid}".hairStyle duzeltildi')
        if look.get("print") not in PRINTS:
            look["print"] = "star"; fixes.append(f'"{cid}".print duzeltildi')
        if look.get("cheeks") not in CHEEKS:
            look["cheeks"] = "none"; fixes.append(f'"{cid}".cheeks duzeltildi')
        look.setdefault("acc", {})
    # ---- objects
    for oid, o in objs.items():
        if not isinstance(o.get("parts"), list) or not o["parts"]:
            errors.append(f'obje "{oid}": parts bos')
            continue
        for p in o["parts"]:
            if p.get("shape") not in ("box", "sphere", "cylinder", "cone"):
                p["shape"] = "box"; fixes.append(f'obje "{oid}": bilinmeyen sekil kutuya cevrildi')
            if not isinstance(p.get("size"), list) or not p["size"]:
                p["size"] = [0.3, 0.3, 0.3]; fixes.append(f'obje "{oid}": size eklendi')
            if not HEX.match(str(p.get("color", ""))):
                p["color"] = "#cccccc"; fixes.append(f'obje "{oid}": renk duzeltildi')
    # ---- places
    for pid, pl in places.items():
        items = pl.get("items", [])
        keep = []
        for it in items:
            if it.get("obj"):
                if it["obj"] not in objs:
                    fixes.append(f'yer "{pid}": bilinmeyen obje "{it["obj"]}" atlandi'); continue
            elif it.get("part") not in PARTS:
                fixes.append(f'yer "{pid}": bilinmeyen parca "{it.get("part")}" atlandi'); continue
            keep.append(it)
        pl["items"] = keep
        if pl.get("mood") and pl["mood"] not in MOODS:
            pl["mood"] = "day"; fixes.append(f'yer "{pid}": mood duzeltildi')
    if not places:
        errors.append("en az bir yer (places) gerekli")
    if errors:
        return s, fixes, errors

    # ---- lines / shots
    only_place = next(iter(places)) if len(places) == 1 else None
    first_actor = next(iter(cast), None)
    if not s["lines"]:
        errors.append("lines bos")
    for li, line in enumerate(s["lines"]):
        if not str(line.get("text", "")).strip():
            errors.append(f"satir {li + 1}: text bos")
            continue
        if not line.get("shots"):
            line["shots"] = [{}]; fixes.append(f"satir {li + 1}: sahne yoktu, bir tane eklendi")
        last_place = None
        for si, sh in enumerate(line["shots"]):
            tag = f"satir {li + 1} sahne {si + 1}"
            if not sh.get("place") or sh["place"] not in places:
                if sh.get("place"):
                    errors.append(f'{tag}: "{sh["place"]}" adli yer tanimli degil')
                    continue
                sh["place"] = last_place or only_place or next(iter(places))
                fixes.append(f"{tag}: yer eklendi ({sh['place']})")
            last_place = sh["place"]
            if sh.get("mood") and sh["mood"] not in MOODS:
                sh["mood"] = places[sh["place"]].get("mood", "day"); fixes.append(f"{tag}: mood duzeltildi")
            acts = sh.setdefault("actors", {})
            for aid in list(acts):
                if aid not in cast:
                    errors.append(f'{tag}: "{aid}" adli karakter cast icinde yok')
                    continue
                a = acts[aid]
                act = a.get("act")
                if act and act not in ACTS:
                    a["act"] = ACT_ALIAS.get(act, "idle"); fixes.append(f'{tag}: act "{act}" -> "{a["act"]}"')
                emo = a.get("emo")
                if emo and emo not in EMOS:
                    a["emo"] = EMO_ALIAS.get(emo, "happy"); fixes.append(f'{tag}: emo "{emo}" -> "{a["emo"]}"')
                if a.get("hold") and a["hold"] not in objs:
                    del a["hold"]; fixes.append(f"{tag}: bilinmeyen hold kaldirildi")
                for k in ("at", "to"):
                    if k in a and not (isinstance(a[k], list) and len(a[k]) in (2, 3)):
                        del a[k]; fixes.append(f"{tag}: {aid}.{k} gecersizdi, kaldirildi")
            for o in sh.get("objects", []):
                if o.get("id") not in objs:
                    errors.append(f'{tag}: obje "{o.get("id")}" objects icinde yok')
            cam = sh.setdefault("cam", {})
            if cam.get("size") not in SIZES:
                if cam.get("size"):
                    fixes.append(f'{tag}: cam.size "{cam["size"]}" -> medium')
                cam["size"] = "medium"
            if cam.get("move") and cam["move"] not in MOVES:
                fixes.append(f'{tag}: cam.move "{cam["move"]}" -> drift'); cam["move"] = "drift"
            ang = cam.get("angle")
            if ang and ang not in ANGLES and not str(ang).startswith("az:"):
                fixes.append(f'{tag}: cam.angle "{ang}" -> front'); cam["angle"] = "front"
            f = cam.get("focus")
            if f is None:
                cam["focus"] = next(iter(acts), first_actor)
                fixes.append(f"{tag}: cam.focus eklendi ({cam['focus']})")
            elif isinstance(f, str):
                if f.startswith("obj:"):
                    if f[4:] not in objs:
                        errors.append(f'{tag}: cam.focus "{f}" -> obje tanimli degil')
                elif f not in cast and f != "center":
                    errors.append(f'{tag}: cam.focus "{f}" tanimli degil')
            on = sh.get("on")
            if on and isinstance(cam.get("focus"), str) and cam["focus"] in cast:
                # a spoken object must be what the camera shows: the focus becomes that object when one matches
                for oid, o in objs.items():
                    if any(on.casefold().startswith(w.casefold()) or w.casefold().startswith(on.casefold()) for w in o.get("words", [])) and any(x.get("id") == oid for x in sh.get("objects", [])) :
                        cam["focus"] = f"obj:{oid}"; fixes.append(f'{tag}: "{on}" kelimesinde kamera "{oid}" nesnesine cevrildi')
                        break
    return s, fixes, errors

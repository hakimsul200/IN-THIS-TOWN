"""Ready sets built from worldgen pieces. REG maps a set name to (builder, metadata). tools/make_sets.py writes the
<name>.py / <name>.json pair the engine expects for each entry. Add a set here, run make_sets, done."""
import math
import random

import worldgen as W
from worldgen import M
from sets import Batch

REG = {}


def reg(name, use, look="day", surface="concrete", stage=(-22, -6, 22, 8), region=None):
    def deco(fn):
        REG[name] = dict(fn=fn, use=use, look=look, surface=surface, stage=list(stage))
        return fn
    return deco


def _begin(kind, name):
    W.reset()
    W.ground(kind)
    return Batch(name)


# ============================================================ street families (seeded variants)
def _street(seed, style):
    def f(rng, lk):
        R = random.Random(seed)
        gk = {"suburb": "grass", "city": "concrete", "oldtown": "cobble", "village": "dirt", "snow": "snow", "arab": "sand", "gulf": "sand"}[style]
        B = _begin(gk, "street")
        W.sidewalk(B, -7, 7, color="#d3cfc6" if style in ("oldtown", "arab", "village") else "#c9c9cf")
        W.road(B, 10, 22, color="#4a4d57" if style not in ("oldtown", "village", "arab") else "#8d8579", lines=style in ("suburb", "city", "snow", "gulf"))
        W.sidewalk(B, 22, 28, color="#c9c9cf")
        for side, y0 in ((1, -26), (-1, 46)):
            x = -110
            while x < 110:
                w = R.choice((18, 20, 22, 24))
                if style == "suburb":
                    W.house(B, x + w / 2, y0, w, 16, R.choice((10, 11, 12)), R, R.choice(("suburb", "gable", "tile")), side)
                    if R.random() < 0.7:
                        W.tree(B, x + w / 2 + R.uniform(-8, 8), y0 + side * 14, R.uniform(0.9, 1.4), R, R.choice(("round", "pine")))
                elif style == "snow":
                    W.house(B, x + w / 2, y0, w, 16, 11, R, "gable", side, roof="#f3f7fb")
                    W.tree(B, x + w / 2 + 9, y0 + side * 12, 1.2, R, "pine")
                elif style == "city":
                    if R.random() < 0.55:
                        W.apartment(B, x + w / 2, y0, w, 16, R.randint(4, 10), R, face=side)
                    else:
                        W.shop(B, x + w / 2, y0 + side * -2, w - 2, 12, R.choice((7, 8, 9)), R, face=side)
                elif style == "oldtown":
                    h = R.choice((11, 13, 15))
                    col = R.choice(("#c9a86a", "#b5523b", "#e8d6a8", "#7d9bb3", "#d9b18a"))
                    B.box((x + w / 2, y0, h / 2), (w - 2, 12, h), M(col, 0.85))
                    B.box((x + w / 2, y0 + side * 2.0, h * 0.78), (w, 14, 3.0), M(col, 0.8))
                    B.cone((x + w / 2, y0, h), w * 0.7, 0.0, 4.2, M("#b8532f", 0.85), 4, math.pi / 4)
                    W.windows(B, x + w / 2, y0 + side * 6.8, w - 4, h, 2, 3, face=side, z0=3.5)
                elif style == "village":
                    W.house(B, x + w / 2, y0, w - 2, 14, 8, R, R.choice(("flat", "tile")), side, wall=R.choice(("#d9c3a0", "#c9b48f", "#e2d2b5")), roof="#8a6a4a")
                    W.cypress(B, x + w / 2 + 9, y0 + side * 10, R.uniform(0.9, 1.3))
                elif style in ("arab", "gulf"):
                    h = R.choice((9, 11, 13))
                    W.house(B, x + w / 2, y0, w - 2, 14, h, R, R.choice(("flat", "flat", "dome")), side, wall=R.choice(("#e8d6b0", "#dcc79a", "#f0e4c8")), roof="#c9a86a")
                    if style == "arab" and R.random() < 0.18:
                        W.minaret(B, x + w / 2 + 6, y0 - side * 4, 26)
                x += w + R.choice((4, 6, 9))
        if style in ("suburb", "city", "snow", "gulf"):
            for x in range(-100, 100, R.choice((26, 30, 36))):
                W.car(B, x, R.choice((13.0, 19.0)), R.choice((0, 180)), rng=R)
        if style in ("oldtown",):
            for x in range(-90, 90, 40):
                W.lamp(B, x, 8, 7, "#2a2f3a")
        if style == "gulf":
            for x in range(-100, 100, 30):
                W.palm(B, x, 30, 1.0, R)
            W.burj(B, -60, -120, 150)
        if style in ("suburb", "city", "snow"):
            W.street_furniture(B, R, -100, 100, 6.0)
        B.build()
    return f


for n, (seed, st, use) in {
    "street_suburb_a": (11, "suburb", "quiet suburban street, neighbours, kids walking, mailbox, family houses"),
    "street_suburb_b": (23, "suburb", "another suburban street with different houses: cul-de-sac feel, morning, school bus stop"),
    "street_suburb_c": (37, "suburb", "residential street at a different corner: garden fences, parked cars, trees"),
    "street_city_a": (5, "city", "busy city street with apartment blocks and shops, traffic, pedestrians"),
    "street_city_b": (41, "city", "downtown avenue: shop awnings, tall buildings, taxis, rush hour"),
    "street_snow": (8, "snow", "snowy street in winter, snow roofs, pine trees, cold morning, Christmas"),
    "street_oldtown_tr": (17, "oldtown", "Turkish old town street: cobblestones, narrow tall houses with overhangs, lamps (Istanbul, Anatolia)"),
    "village_tr": (29, "village", "Turkish village road: stone and adobe houses, poplars, dirt road (Anatolia, grandma's village)"),
    "street_arab": (13, "arab", "Arab town street: sand-coloured flat-roof houses, domes, a minaret, desert light"),
    "street_gulf": (19, "gulf", "Gulf city boulevard: palms, a giant tower, modern white cars, sand colours (Dubai, Doha)"),
}.items():
    reg(n, use, "day", "concrete")(_street(seed, st))


# ============================================================ house fronts (the house itself, close)
def _house_front(seed, style, wall, roof, yard="grass"):
    def f(rng, lk):
        R = random.Random(seed)
        B = _begin(yard, "hf")
        W.sidewalk(B, 8, 22)
        W.road(B, 26, 40)
        W.house(B, 0, -24, 34, 20, 14, R, style, 1, wall=wall, roof=roof)
        B.box((0, -2, 0.1), (6, 28, 0.2), M("#cfc6b8", 0.9))
        W.fence(B, -40, -6, -8) if yard != "snow" else None
        W.fence(B, 6, 40, -8) if yard != "snow" else None
        for x in (-16, 16):
            W.tree(B, x, -10, 1.3, R, "pine" if yard == "snow" else "round")
        for k in range(-2, 3):
            B.box((k * 7, -11, 0.6), (3.0, 1.4, 1.2), M("#e0508a" if k % 2 else "#f2c230", 0.8))
        for x in (-80, -50, 52, 84):
            W.house(B, x, -34, 22, 16, 11, R, "suburb", 1)
        for x in range(-60, 60, 34):
            W.car(B, x, 32, 0, rng=R)
        B.build()
    return f


reg("house_front_a", "front of a family house: porch, door, garden, coming home / leaving", "day", "grass")(_house_front(3, "suburb", "#f2d5a0", "#a64b3c"))
reg("house_front_b", "front of a blue family house with a gable roof", "day", "grass")(_house_front(4, "gable", "#a9c7e8", "#4a4a55"))
reg("house_front_c", "front of a pink tile-roof house", "day", "grass")(_house_front(6, "tile", "#e8a598", "#b8532f"))
reg("house_front_snow", "front of a house in winter snow", "day", "grass")(_house_front(7, "gable", "#e9e4d8", "#f3f7fb", "snow"))
reg("house_front_tr", "front of a Turkish village house: stone wall, flat roof, courtyard (grandma's house)", "day", "grass")(_house_front(9, "flat", "#d9c3a0", "#8a6a4a", "dirt"))


# ============================================================ nature
def _nature(kind):
    def f(rng, lk):
        R = random.Random(hash(kind) & 0xffff)
        if kind == "forest":
            B = _begin("grass", "nat")
            for i in range(160):
                x, y = R.uniform(-160, 160), R.uniform(-150, 60)
                if abs(x) < 14 and -6 < y < 12:
                    continue
                W.tree(B, x, y, R.uniform(1.0, 2.0), R, R.choice(("round", "pine", "pine")))
            for i in range(20):
                W.rock(B, R.uniform(-60, 60), R.uniform(-60, 10), R.uniform(0.8, 1.6))
            B.box((0, 14, 0.04), (400, 5, 0.08), M("#a67c52", 0.95))
        elif kind == "mountain":
            B = _begin("grass", "nat")
            for i, x in enumerate(range(-200, 220, 70)):
                W.mountain(B, x + R.uniform(-15, 15), -150 - R.uniform(0, 60), R.uniform(0.9, 1.5))
            for i in range(40):
                W.tree(B, R.uniform(-120, 120), R.uniform(-90, -14), R.uniform(1, 1.8), R, "pine")
            B.box((0, 6, 0.04), (400, 5, 0.08), M("#a67c52", 0.95))
        elif kind == "beach":
            B = _begin("sand", "nat")
            B.box((0, -200, 0.02), (900, 260, 0.06), M("#3aa7e8", 0.08))
            B.box((0, -66, 0.03), (900, 6, 0.08), M("#f3fbff", 0.5))
            for i in range(12):
                W.palm(B, R.uniform(-90, 90), R.uniform(16, 40), R.uniform(0.9, 1.3), R)
            for x in (-20, 24):
                B.cone((x, -18, 0.0), 6.5, 0.0, 5.0, M("#d93636" if x < 0 else "#2f6fdb", 0.7), 8)
                B.box((x, -18, 2.5), (0.3, 0.3, 5.0), M("#f2f2f2"))
            W.boat(B, 60, -90, 15)
            W.lighthouse(B, -70, -40, 20)
        elif kind == "desert":
            B = _begin("dune", "nat")
            for i in range(14):
                W.dune(B, R.uniform(-260, 260), R.uniform(-260, -40), R.uniform(0.8, 1.5))
            for i in range(14):
                W.cactus(B, R.uniform(-60, 60), R.uniform(-60, -12), R.uniform(0.8, 1.4))
            for i in range(8):
                W.rock(B, R.uniform(-80, 80), R.uniform(-70, -10), R.uniform(0.8, 1.6), "#b89a6a")
        elif kind == "farm":
            B = _begin("grass", "nat")
            for k in range(8):
                B.box((-90 + k * 26, -44, 0.2), (18, 70, 0.4), M("#8a6a3c" if k % 2 else "#6fa843", 0.9))
            B.box((60, -30, 6), (22, 16, 12), M("#b8412b", 0.85)); B.cone((60, -30, 12), 17, 0.0, 6, M("#6b2a1c", 0.85), 4, math.pi / 4)
            B.cone((36, -24, 0), 4, 4, 14, M("#c9c9cf", 0.5), 10); B.cone((36, -24, 14), 4.4, 0.0, 3, M("#8a8f9c", 0.6), 10)
            W.fence(B, -100, 100, -8, "#9a6a3c")
            for i in range(5):
                W.animal(B, R.choice(("cow", "sheep", "horse", "goat")), R.uniform(-50, 50), R.uniform(-20, -10), R.uniform(0, 360))
            W.tree(B, -30, -16, 1.6, R)
        elif kind == "winter":
            B = _begin("snow", "nat")
            for i in range(120):
                W.tree(B, R.uniform(-150, 150), R.uniform(-140, 40), R.uniform(1, 1.8), R, "pine")
            for x in (-160, 0, 150):
                W.mountain(B, x, -200, 1.3)
        elif kind == "lake":
            B = _begin("grass", "nat")
            B.cone((0, -105, 0.0), 62, 62, 0.12, M("#3aa7e8", 0.08), 28)
            for i in range(60):
                a = R.uniform(0, 6.28); r = R.uniform(70, 150)
                W.tree(B, math.cos(a) * r, math.sin(a) * r - 50, R.uniform(1, 1.8), R, R.choice(("round", "pine")))
            B.box((0, -22, 0.2), (14, 40, 0.4), M("#9a6a3c", 0.8))
            for k in range(6):
                B.box((-6.5, -4 - k * 7, 0.9), (0.6, 0.6, 1.4), M("#6b4423")); B.box((6.5, -4 - k * 7, 0.9), (0.6, 0.6, 1.4), M("#6b4423"))
            W.boat(B, 22, -70, 70, "#d9a066")
        B.build()
    return f


for n, (k, use, sf) in {
    "nature_forest": ("forest", "forest, camping, hiking, wolves, lost in the woods", "grass"),
    "nature_mountain": ("mountain", "mountains and pines, a trail, hunters, climbers", "grass"),
    "nature_beach": ("beach", "beach, sea, palms, lighthouse, boat, summer holiday (Miami, Antalya, Bodrum)", "grass"),
    "nature_desert": ("desert", "desert dunes, cacti, rocks, lost in the sand, caravan", "grass"),
    "nature_farm": ("farm", "farm and village fields, barn, silo, cows, sheep, horses, grandpa's farm", "grass"),
    "nature_winter": ("winter", "snowy pine forest, mountains, Christmas, North Pole style", "grass"),
    "nature_lake": ("lake", "lake with a wooden pier and a boat, fishing, picnic", "grass"),
}.items():
    reg(n, use, "day", sf)(_nature(k))


# ============================================================ culture sets (landmarks)
@reg("istanbul_maiden_tower", "Istanbul, the Maiden's Tower (Kiz Kulesi) on the Bosphorus, seagulls, ferries, simit sellers", "day", "concrete")
def _maiden(rng, lk):
    R = random.Random(2)
    B = _begin("water", "kk")
    B.box((0, 0, 0.12), (150, 26, 0.24), M("#c9bfae", 0.9))                      # promenade
    for x in range(-70, 71, 14):
        B.box((x, -13.5, 0.7), (0.5, 0.5, 1.4), M("#333a46", 0.5))
    B.box((0, -13.5, 1.4), (150, 0.3, 0.3), M("#333a46", 0.5))
    B.cone((26, -120, 0.0), 22, 14, 5.5, M("#8b8f98", 0.95), 10)                  # rock islet
    B.cone((26, -120, 5.5), 10.5, 9.0, 11, M("#efe6d2", 0.85), 12)               # white tower body
    B.cone((26, -120, 16.5), 11.5, 11.5, 1.0, M("#b9a98a", 0.8), 12)
    B.cone((26, -120, 17.5), 9.2, 9.2, 5.0, M("#efe6d2", 0.85), 12)
    B.cone((26, -120, 22.5), 10.0, 0.0, 9.0, M("#4a4a55", 0.6), 12)               # grey dome
    B.box((26, -120, 31.5 + 1.2), (0.3, 0.3, 3.0), M("#555a66"))
    B.box((27.4, -120, 33.2), (2.6, 0.15, 1.5), M("#d93636"))
    for i in range(3):
        W.boat(B, -40 + i * 55, -62 - i * 14, 8 + i * 12, ["#fff8ec", "#d93636", "#2f6fdb"][i])
    for x in (-30, 8):                                                              # simit cart
        B.box((x, -4, 1.4), (4.6, 2.4, 2.8), M("#c0392b", 0.7)); B.box((x, -4, 3.4), (4.8, 2.6, 0.3), M("#f2c230", 0.7))
        B.box((x, -4.2, 4.6), (4.0, 1.6, 2.2), M("#c9893a", 0.8))
    for x in range(-60, 60, 30):
        W.lamp(B, x, -10.5, 8, "#2a2f3a")
    for k in range(8):
        W.bench(B, -56 + k * 16, -8.0, 0)
    for x in range(-110, 120, 22):                                                  # city behind the camera side
        W.house(B, x, 70, 18, 14, R.choice((11, 14, 17)), R, "tile", -1, wall=R.choice(("#d9b18a", "#e8d6a8", "#b5523b", "#c9a86a")))
    W.mosque(B, -70, 110, 30, 24, 12)
    B.build()


@reg("istanbul_galata", "Istanbul, Galata Tower square: cobbles, old tram, Ottoman houses, cats, tea gardens", "day", "concrete")
def _galata(rng, lk):
    R = random.Random(4)
    B = _begin("cobble", "gt")
    W.tower(B, 0, -60, 9.0, 52.0, "#c2b49a", "#4a5a4a", 16, balcony_z=40, flag=True)
    W.sidewalk(B, -8, 8, color="#a89f91")
    for x in range(-100, 101, 24):
        if abs(x) < 20:
            continue
        B.box((x, -34, 7), (18, 12, 14), M(R.choice(("#d9b18a", "#e8d6a8", "#b5523b", "#7d9bb3")), 0.85))
        B.cone((x, -34, 14), 14, 0.0, 4.4, M("#b8532f", 0.85), 4, math.pi / 4)
        W.windows(B, x, -28, 14, 14, 2, 3, face=1, z0=3.5)
    B.box((0, 28, 0.15), (300, 3, 0.1), M("#6a6e78", 0.5))
    W.tram(B, -30, 28)
    for x in (-24, 24):
        W.lamp(B, x, 12, 8, "#2a2f3a")
    for i in range(3):
        W.animal(B, "cat", R.uniform(-18, 18), R.uniform(2, 10), R.uniform(0, 360), 1.2)
    B.build()


@reg("turkish_bazaar", "Turkish covered bazaar (Grand Bazaar, carsi): arches, hanging lanterns, rugs, spice and tea stalls", "day", "concrete")
def _bazaar(rng, lk):
    R = random.Random(6)
    B = _begin("stone", "bz")
    for x in range(-100, 101, 20):
        W.arch(B, x, -4, 14, 12, 2.2, "#d9c9a8", 26)
    B.box((0, -4, 14.6), (240, 26, 0.6), M("#c9b68f", 0.9))
    B.box((0, -18, 7), (240, 1.0, 14), M("#d9c9a8", 0.9))
    cols = ["#d93636", "#2f6fdb", "#f2c230", "#2fb36b", "#e07a1f"]
    for x in range(-96, 97, 24):
        W.stall(B, x, -14, R.choice(cols))
        W.stall(B, x + 12, 12, R.choice(cols), yaw=180)
        W.lantern_string(B, x - 10, x + 10, -4, 11.5, 7)
    for x in (-30, 6, 38):
        W.carpet(B, x, -9, 9, 5, R.choice(("#a8322d", "#2f4a8a")), "#e8c040")
    for x in (-50, 18):
        B.cone((x, -11, 0.0), 1.6, 1.0, 3.2, M("#c0392b", 0.4), 12)
    B.build()


@reg("anatolia_village_square", "Turkish village square: plane tree, tea house (kahvehane), mosque, fountain, tractor", "day", "concrete")
def _tr_village(rng, lk):
    R = random.Random(8)
    B = _begin("dirt", "av")
    B.cone((0, -10, 0.0), 16, 16, 0.12, M("#c9bfae", 0.9), 24)
    B.cone((0, -10, 0.12), 2.6, 2.6, 2.4, M("#8b8f98", 0.7), 10); B.cone((0, -10, 2.4), 3.4, 3.4, 0.5, M("#3aa7e8", 0.08), 10)
    W.tree(B, -22, -14, 2.2, R)
    B.box((26, -26, 4.5), (24, 14, 9), M("#d9c3a0", 0.85)); B.box((26, -18.5, 2.2), (22, 3, 0.5), M("#9a6a3c", 0.8))
    for x in (18, 26, 34):
        B.box((x, -18.5, 1.2), (0.3, 0.3, 2.4), M("#6b4423"))
    for x in (-3, 6):
        W.table(B, x + 26, -14, 4.0, 3.0, 2.2); W.chair(B, x + 24, -12); W.chair(B, x + 28, -12)
    W.mosque(B, -48, -50, 22, 18, 9, "#4c9a8a")
    for x in (-80, -60, 56, 78):
        W.house(B, x, -34, 20, 14, 8, R, "flat", 1, wall=R.choice(("#d9c3a0", "#c9b48f")), roof="#8a6a4a")
    B.box((-40, 6, 2.2), (9, 5, 3.6), M("#2fb36b", 0.5)); B.box((-37, 6, 5.4), (4.6, 4.4, 2.8), M("#2fb36b", 0.5))
    for x in (-43, -37):
        B.box((x, 3.4, 1.4), (2.8, 0.8, 2.8), M("#22252b", 0.9)); B.box((x, 8.6, 1.4), (2.8, 0.8, 2.8), M("#22252b", 0.9))
    for k in range(8):
        W.cypress(B, -90 + k * 26, -80, 1.1)
    B.build()


@reg("egypt_pyramids", "Egypt: the pyramids of Giza and the Sphinx in the desert, camels, palms, Cairo holiday", "day", "grass")
def _egypt(rng, lk):
    R = random.Random(12)
    B = _begin("dune", "eg")
    W.pyramid(B, 10, -150, 1.8); W.pyramid(B, -70, -190, 1.5); W.pyramid(B, 100, -210, 1.2)
    W.sphinx(B, -30, -60, 1.3)
    for i in range(8):
        W.dune(B, R.uniform(-300, 300), R.uniform(-280, -230), R.uniform(0.9, 1.6))
    for i in range(5):
        W.animal(B, "camel", R.uniform(-40, 40), R.uniform(10, 24), R.uniform(0, 360), 1.2)
    for i in range(7):
        W.palm(B, R.uniform(-90, 90), R.uniform(30, 60), R.uniform(0.9, 1.3), R)
    for x in (-24, 24):
        B.cone((x, -8, 0.0), 6, 0.0, 6, M("#f0e4c8", 0.9), 4, math.pi / 4)
        W.carpet(B, x, -2, 7, 4, "#a8322d", "#e8c040")
    B.build()


@reg("arabian_desert_camp", "Arabian desert camp at golden hour: tents, camels, campfire, dunes, Gulf / Saudi / Bedouin story", "day", "grass")
def _arab_camp(rng, lk):
    R = random.Random(14)
    B = _begin("dune", "ac")
    for i in range(12):
        W.dune(B, R.uniform(-300, 300), R.uniform(-260, -60), R.uniform(0.9, 1.6))
    for x in (-34, 0, 34):
        B.cone((x, -22, 0.0), 11, 0.0, 9, M("#6b4a3a" if x else "#3a3a44", 0.9), 6, 0.3)
        B.box((x, -11.4, 2.0), (3.6, 0.2, 4.0), M("#2a2a2f", 0.9))
    B.cone((0, 1, 0.0), 1.9, 1.5, 0.5, M("#4a4a4a", 0.95), 8)
    for a in range(0, 360, 60):
        B.box((math.cos(math.radians(a)) * 0.8, 1 + math.sin(math.radians(a)) * 0.8, 0.9), (0.4, 0.4, 1.4), M("#ff9f43", 0.2), a)
    for i in range(4):
        W.animal(B, "camel", R.uniform(-60, 60), R.uniform(-40, -26), R.uniform(0, 360), 1.2)
    for x in (-8, 8):
        W.carpet(B, x, 6, 8, 5, "#a8322d", "#2f4a8a")
    for i in range(10):
        W.rock(B, R.uniform(-80, 80), R.uniform(-90, -50), R.uniform(0.8, 1.6), "#b89a6a")
    B.build()


@reg("arab_souk", "Arab souk / old market alley: stone arches, lanterns, spice stalls, rugs (Cairo, Marrakesh, Riyadh, Baghdad)", "day", "concrete")
def _souk(rng, lk):
    R = random.Random(16)
    B = _begin("stone", "sk")
    for x in range(-100, 101, 18):
        W.arch(B, x, -4, 12, 11, 2.0, "#e0cfa8", 24)
    B.box((0, -4, 13.4), (240, 26, 0.6), M("#b8a37c", 0.9))
    B.box((0, -17.5, 7), (240, 1.0, 14), M("#e0cfa8", 0.9))
    cols = ["#e07a1f", "#2fb36b", "#d93636", "#8e44ad"]
    for x in range(-96, 97, 24):
        W.stall(B, x, -13, R.choice(cols), goods=("#e8402a", "#f2c230", "#8e44ad", "#4cb04a"))
        W.lantern_string(B, x - 10, x + 10, -3, 10.6, 8, ("#ffd32a", "#ff9f43", "#ff6b6b"))
    for x in (-40, 12, 52):
        W.carpet(B, x, -8, 8, 5, R.choice(("#a8322d", "#1f4a6a")), "#e8c040")
    for x in (-60, 30):
        B.cone((x, 4, 0.0), 1.5, 1.1, 3.4, M("#c9893a", 0.5), 12)
    B.build()


@reg("persian_garden", "Persian garden / Iran: tiled iwan archway, long pool, cypress trees, rose beds, teahouse (Isfahan, Shiraz)", "day", "grass")
def _persian(rng, lk):
    R = random.Random(18)
    B = _begin("grass", "pg")
    B.box((0, -2, 0.08), (30, 92, 0.1), M("#e6d9bf", 0.8))
    for sx in (-1, 1):
        B.box((sx * 11, -2, 0.16), (6, 90, 0.2), M("#3aa7e8", 0.06))
    for k in range(-5, 6):
        W.cypress(B, -16, -2 + k * 8, 1.1); W.cypress(B, 16, -2 + k * 8, 1.1)
    B.box((0, -60, 11), (46, 14, 22), M("#e8dcc0", 0.85))
    B.box((0, -52.6, 8), (14, 0.5, 16), M("#1f6fb5", 0.4)); B.box((0, -52.4, 6), (9, 0.5, 11), M("#0f3f7a", 0.4))
    B.cone((0, -60, 22), 12, 12, 1.4, M("#e8dcc0", 0.8), 16); B.cone((0, -60, 23.4), 12, 3.5, 11, M("#25b5c8", 0.3), 16)
    for sx in (-1, 1):
        W.minaret(B, sx * 26, -56, 30, 1.6, "#e8dcc0", "#25b5c8")
    for x in (-24, 24):
        for y in (-30, 10):
            B.box((x, y, 0.3), (8, 8, 0.6), M("#7a3a2a", 0.9))
            for k in range(8):
                B.cone((x + R.uniform(-3, 3), y + R.uniform(-3, 3), 0.6), 0.5, 0.0, 0.9, M("#e0508a" if k % 2 else "#d93636", 0.8), 6)
    W.carpet(B, 0, 12, 10, 6, "#a8322d", "#2f4a8a")
    B.build()


@reg("kabul_market", "Afghanistan: mud-brick bazaar street under snowy mountains, stalls, bicycles, pomegranates (Kabul, Herat)", "day", "concrete")
def _kabul(rng, lk):
    R = random.Random(20)
    B = _begin("dirt", "kb")
    for x in range(-260, 261, 80):
        W.mountain(B, x + R.uniform(-10, 10), -240, 1.5)
    W.sidewalk(B, -7, 7, color="#b59f80")
    for side, y0 in ((1, -24), (-1, 44)):
        x = -100
        while x < 100:
            w = R.choice((16, 20, 24))
            B.box((x + w / 2, y0, 5.5), (w - 1, 12, 11), M(R.choice(("#b89a6a", "#a8885a", "#c9a878")), 0.95))
            B.box((x + w / 2, y0, 11.3), (w + 0.4, 12.4, 0.8), M("#8a7050", 0.95))
            W.windows(B, x + w / 2, y0 + side * 6, w - 4, 11, 1, 2, face=side, z0=4.0, color="#3a4a5a")
            x += w + R.choice((2, 4))
    for x in range(-90, 91, 26):
        W.stall(B, x, -10 if (x // 26) % 2 else 9, R.choice(("#d93636", "#2f6fdb", "#e07a1f")), goods=("#a8322d", "#e8402a", "#f2c230"))
    B.build()


@reg("jerusalem_old_city", "Jerusalem old city: golden stone walls and alleys, a gold dome, stairs, market corner (Israel / Palestine)", "day", "concrete")
def _jerusalem(rng, lk):
    R = random.Random(22)
    B = _begin("stone", "jr")
    B.box((0, -52, 9), (260, 6, 18), M("#d9c49a", 0.9))
    for x in range(-120, 121, 10):
        B.box((x, -52, 18.6), (5, 6.4, 1.6), M("#d9c49a", 0.9))
    B.cone((20, -80, 0.0), 22, 22, 18, M("#e0cba0", 0.9), 16)
    B.cone((20, -80, 18), 24, 24, 0.8, M("#c9b68f", 0.8), 16)
    B.cone((20, -80, 18.8), 17, 3.2, 12, M("#e8b923", 0.25), 16)
    for x in range(-100, 101, 26):
        h = R.choice((10, 13, 16))
        B.box((x, -30, h / 2), (20, 14, h), M("#d9c49a", 0.9)); B.box((x, -30, h + 0.4), (20.6, 14.6, 0.8), M("#c9b68f", 0.9))
        W.windows(B, x, -23, 16, h, 2, 3, face=1, z0=3.5, color="#4a5a6a")
        W.arch(B, x + 13, -8 if x % 2 else -4, 6, 8, 1.6, "#d9c49a", 3)
    for k in range(8):
        B.box((-30 + k * 1.4, 20 + k * 0.0, 0.2 + k * 0.45), (1.4, 14, 0.4), M("#cdb98f", 0.9))
    for x in (-34, 28):
        W.stall(B, x, -12, "#2f6fdb")
    B.build()


@reg("nyc_liberty", "New York harbour: Statue of Liberty, Manhattan skyline across the water, ferry, seagulls, USA", "day", "concrete")
def _nyc(rng, lk):
    R = random.Random(24)
    B = _begin("water", "ny")
    B.box((0, 0, 0.15), (260, 24, 0.3), M("#c9c9cf", 0.85))
    for x in range(-110, 111, 12):
        B.box((x, -12.5, 0.7), (0.4, 0.4, 1.4), M("#333a46"))
    B.box((0, -12.5, 1.4), (260, 0.3, 0.3), M("#333a46"))
    B.cone((60, -120, 0.0), 26, 20, 3.5, M("#6fa843", 0.9), 12)
    W.liberty(B, 60, -120, 1.6)
    for i, x in enumerate(range(-200, 40, 14)):
        W.skyscraper(B, x, -250 - R.uniform(0, 30), R.uniform(8, 14), R.uniform(40, 120), R.choice(("#6e8fb4", "#8ca0b8", "#9fb6cf", "#7d8fa8")), True)
    W.boat(B, -60, -70, 20, "#f2c230"); W.boat(B, 20, -100, 170, "#e8e8ee")
    for k in range(8):
        W.bench(B, -80 + k * 22, -6, 0)
    for x in range(-100, 101, 30):
        W.lamp(B, x, -9.5, 9, "#22252b")
    for x in (-18, 14):
        B.box((x, -4, 1.4), (4.0, 2.4, 2.6), M("#e8e8ee", 0.5)); B.box((x, -4, 3.8), (4.6, 4.6, 0.3), M("#d93636", 0.6))
    B.build()


@reg("miami_beach", "Miami / Florida beach: art-deco pastel hotels, palms, lifeguard towers, boardwalk, ocean, sports cars", "day", "concrete")
def _miami(rng, lk):
    R = random.Random(26)
    B = _begin("sand", "mi")
    B.box((0, -150, 0.03), (900, 200, 0.06), M("#3ac0e8", 0.08)); B.box((0, -52, 0.04), (900, 6, 0.08), M("#f3fbff", 0.5))
    B.box((0, 6, 0.15), (400, 12, 0.3), M("#c9b8a0", 0.9))
    for x in range(-110, 111, 26):
        B.box((x, 38, 7), (22, 12, 14), M(R.choice(("#f7b5c8", "#9fe3d4", "#f7e29a", "#bcd4f2")), 0.7))
        B.box((x, 38, 14.4), (22.6, 12.6, 0.8), M("#ffffff", 0.7))
        for k in range(4):
            B.box((x - 7.5 + k * 5, 31.9, 7), (2.4, 0.2, 5.0), M("#6fc3e8", 0.15))
    for i in range(14):
        W.palm(B, -100 + i * 15 + R.uniform(-3, 3), R.choice((16, 22)), R.uniform(1.0, 1.3), R)
    for x in (-30, 26):
        B.box((x, -24, 3.5), (4.0, 4.0, 7.0), M("#ffffff", 0.6)); B.box((x, -24, 7.4), (5.0, 5.0, 0.8), M("#e8402a", 0.6))
        B.box((x, -20.5, 0.6), (2.0, 4.0, 0.3), M("#9a6a3c"))
    W.car(B, -50, 33, 0, "#f2c230"); W.car(B, 40, 33, 180, "#d93636")
    B.build()


@reg("paris_eiffel", "Paris: Eiffel Tower, cafe terrace, cream stone buildings with iron balconies, French story", "day", "concrete")
def _paris(rng, lk):
    R = random.Random(28)
    B = _begin("cobble", "pa")
    W.eiffel(B, 0, -150, 2.2)
    W.sidewalk(B, -8, 8, color="#bfb8aa")
    for x in range(-110, 111, 26):
        B.box((x, -30, 9), (24, 14, 18), M("#e8dcc0", 0.85)); B.cone((x, -30, 18), 20, 0.0, 6, M("#4a5a6a", 0.7), 4, math.pi / 4)
        W.windows(B, x, -23, 20, 18, 4, 4, face=1, z0=3.0, color="#6a8aa8")
        for k in range(4):
            B.box((x - 7.5 + k * 5, -22.2, 6.4), (2.8, 1.0, 0.2), M("#2a2f3a", 0.4))
    for x in (-30, 26):
        for dx in (-2.6, 0, 2.6):
            B.box((x + dx, -2, 0.6), (1.2, 1.2, 1.2), M("#2a2f3a"))
        W.table(B, x, -2, 3.2, 3.2, 2.2, "#c0392b")
        B.box((x, -6, 5), (9, 0.3, 3.4), M("#c0392b", 0.7), 0)
    for x in range(-100, 101, 32):
        W.lamp(B, x, 10, 9, "#1f2430")
    B.build()


@reg("london_bigben", "London: Big Ben clock tower, red bus, rainy-day brick and stone, British story", "day", "concrete")
def _london(rng, lk):
    R = random.Random(30)
    B = _begin("asphalt", "ld")
    W.sidewalk(B, -8, 8, color="#bdb7ab")
    W.bigben(B, 30, -60)
    B.box((-10, -66, 8), (70, 14, 16), M("#d6c9a8", 0.85))
    for x in range(-100, 111, 22):
        if -30 < x < 20:
            continue
        B.box((x, -32, 8), (20, 14, 16), M("#9a5a44", 0.9)); B.box((x, -32, 16.4), (20.6, 14.6, 0.8), M("#5d4a44"))
        W.windows(B, x, -25, 16, 16, 3, 3, face=1, z0=3.0, color="#a8c4d8")
    W.bus(B, -40, 16, 0, "#d93636"); W.car(B, 20, 14, 180, "#222831")
    for x in (-24, 24):
        B.box((x, 9, 3.3), (2.2, 2.2, 6.6), M("#c0392b", 0.5))
    W.road(B, 10, 24)
    B.build()


@reg("tokyo_street", "Tokyo / Japan street: neon signs, tall narrow buildings, vending machines, cherry trees", "day", "concrete")
def _tokyo(rng, lk):
    R = random.Random(32)
    B = _begin("concrete", "tk")
    W.sidewalk(B, -7, 7); W.road(B, 10, 22)
    for x in range(-100, 101, 14):
        h = R.randint(18, 40)
        B.box((x, -28, h / 2), (13, 12, h), M(R.choice(("#d9d9e2", "#c9d4e2", "#b7c4d4")), 0.7))
        for k in range(h // 7):
            B.box((x, -21.8, 5 + k * 6.5), (10, 0.3, 2.0), M(R.choice(("#ff4d9a", "#2ed5ff", "#ffe44d", "#7dff6b")), 0.2))
    for x in (-24, 14):
        B.box((x, -4, 2.8), (2.2, 2.0, 5.6), M("#d93636", 0.4)); B.box((x, -3, 3.6), (1.4, 0.2, 3.0), M("#bfe3ff", 0.1))
    for x in range(-90, 91, 30):
        W.tree(B, x, -10, 1.0, R, "round")
    W.car(B, -40, 14, 0, "#e8e8ee"); W.car(B, 30, 18, 180, "#222831")
    B.build()


# ============================================================ monsters, fantasy, space
def _stage_scene(kind):
    def f(rng, lk):
        R = random.Random(hash(kind) & 0xfff)
        if kind == "cave":
            B = _begin("stone", "cv")
            for i in range(60):
                B.cone((R.uniform(-90, 90), R.uniform(-90, -14), 0.0), R.uniform(2, 5), 0.0, R.uniform(6, 20), M("#6b6f7a", 0.95), 6, R.random())
            for c in ("#5ad6ff", "#ff7bd5", "#9bff7b"):
                for i in range(6):
                    B.cone((R.uniform(-30, 30), R.uniform(-40, -12), 0.0), 0.8, 0.0, R.uniform(2, 5), M(c, 0.2), 5)
            W.monster(B, "ogre", 20, -16, 200); W.monster(B, "slime", -16, -12, 160)
        elif kind == "haunted":
            B = _begin("grass", "hn")
            B.box((0, -40, 9), (30, 18, 18), M("#5a5560", 0.9)); B.cone((0, -40, 18), 26, 0.0, 14, M("#2f2b36", 0.8), 4, math.pi / 4)
            B.box((-20, -40, 14), (8, 8, 28), M("#5a5560", 0.9)); B.cone((-20, -40, 28), 7, 0.0, 9, M("#2f2b36", 0.8), 4, math.pi / 4)
            W.windows(B, 0, -31, 24, 18, 2, 4, face=1, z0=3.5, color="#ffd23f")
            for x in range(-60, 61, 6):
                B.box((x, -14, 1.0), (0.4, 0.4, 2.0), M("#2a2f3a")); 
            for i in range(30):
                W.tree(B, R.uniform(-100, 100), R.uniform(-110, -52), R.uniform(1, 1.8), R, "pine")
            W.monster(B, "ghost", -14, -10, 0); W.monster(B, "ghost", 18, -20, 0, 1.3); W.monster(B, "spider", 10, -8, 200, 1.2)
        elif kind == "castle":
            B = _begin("grass", "cs")
            B.box((0, -70, 14), (90, 8, 28), M("#b9b9c4", 0.9))
            for x in range(-44, 45, 8):
                B.box((x, -70, 28.8), (4, 8.4, 1.8), M("#b9b9c4", 0.9))
            for x in (-50, 50):
                B.cone((x, -70, 0.0), 8, 8, 40, M("#c9c9d4", 0.85), 10); B.cone((x, -70, 40), 9.5, 0.0, 14, M("#c0392b", 0.7), 10)
            B.box((0, -66, 7), (14, 2, 14), M("#6b4423", 0.8)); pass
            for i in range(26):
                W.tree(B, R.uniform(-140, 140), R.uniform(-130, -86), R.uniform(1.2, 2), R, "pine")
            W.monster(B, "dragon", 24, -22, 200)
        elif kind == "space":
            B = _begin("concrete", "sp")
            B.box((0, -60, 7), (60, 16, 14), M("#d8dce6", 0.4)); B.cone((0, -60, 14), 24, 0.0, 10, M("#8b95a8", 0.4), 10)
            for i in range(16):
                W.rock(B, R.uniform(-90, 90), R.uniform(-110, -20), R.uniform(0.8, 2.0), "#8a8f9c")
            B.cone((-40, -34, 0), 3.6, 3.0, 18, M("#e8e8ee", 0.4), 10); B.cone((-40, -34, 18), 3.0, 0.0, 6, M("#d93636", 0.4), 10)
            for sx in (-1, 1):
                B.box((-40 + sx * 3.6, -34, 3), (1.0, 3.0, 6), M("#d93636", 0.4))
            W.monster(B, "robot", 16, -10, 200); W.monster(B, "slime", -18, -8, 30)
        elif kind == "village_fantasy":
            B = _begin("grass", "vf")
            for x in range(-90, 91, 26):
                W.house(B, x, -30, 18, 14, 9, R, "tile", 1)
            W.tower(B, 0, -80, 6, 44, "#c9c2b0", "#6b3fa0", 12, flag=True)
            for i in range(24):
                W.tree(B, R.uniform(-130, 130), R.uniform(-110, -50), R.uniform(1.2, 2), R)
            W.animal(B, "horse", 18, -8, 200)
        B.build()
    return f


for n, (k, use) in {
    "monster_cave": ("cave", "dark cave with glowing crystals, ogre and slime monsters"),
    "monster_haunted": ("haunted", "haunted mansion garden at night: ghosts, a giant spider"),
    "fantasy_castle": ("castle", "medieval castle with a dragon, knights and kings story"),
    "space_base": ("space", "moon / space base with a rocket and a robot"),
    "fantasy_village": ("village_fantasy", "storybook village with a wizard tower and a horse"),
}.items():
    reg(n, use, "night" if k in ("haunted", "cave") else "day", "grass")(_stage_scene(k))


# ============================================================ interiors (cutaway walls, furniture)
def _interior(kind, seed):
    def f(rng, lk):
        R = random.Random(seed)
        W.reset()
        cfg = {"living": ("#b98a5a", "#efe0c4", "#6b8f71"), "kitchen": ("#d9cdb8", "#f6efe0", "#4f8a8b"), "kids_room": ("#e8c6d9", "#f8e4ef", "#8e6bbf"),
               "classroom_tr": ("#c9b48f", "#f2f0ea", "#2f6f4a"), "shop": ("#a8683a", "#f3d9a4", "#8c3b2a"), "office": ("#8d8f98", "#e9ecf2", "#3d4452"),
               "cafe": ("#7a4a2c", "#e9d3a8", "#4a2f20"), "hospital": ("#dfe6ee", "#f3f7fb", "#7fb3d5"), "garage": ("#8a8f9c", "#c9ccd6", "#5a606c"),
               "mosque_hall": ("#7a3a3a", "#f3efe6", "#4c9a8a"), "bedroom_parents": ("#9a7a5a", "#e8d9e6", "#6b4f8a"), "bakery": ("#c9a06a", "#fff0cf", "#a8522d")}[kind]
        B, (X0, X1, Y0, Y1) = W.room_shell(kind, 38, 26, 11, cfg[0], cfg[1], cfg[2])
        if kind == "living":
            W.sofa(B, -8, -8, 10, "#5d6b8a"); W.tv(B, 8, Y0 + 1.5); W.rug(B, 0, -2, 12, 8); W.shelf(B, -16, Y0 + 1.2); W.plant(B, 15, Y0 + 2, 1.4)
            W.table(B, -6, -2, 6, 3, 1.6, "#9a6a3c")
        elif kind == "kitchen":
            W.counter(B, -10, Y0 + 2, 14); W.fridge(B, 4, Y0 + 2); W.counter(B, 12, Y0 + 2, 8); W.table(B, 0, 0, 9, 5)
            for sx in (-3, 0, 3):
                W.chair(B, sx, 4, -1)
        elif kind == "kids_room":
            W.bed(B, -12, Y0 + 6.0); W.desk(B, 10, Y0 + 3, 1); W.shelf(B, 16, Y0 + 1.2, 6, 8, ("#ff7bd5", "#5ad6ff", "#ffe44d", "#9bff7b")); W.rug(B, 2, 2, 11, 8, "#8e6bbf", "#ffd23f")
        elif kind == "classroom_tr":
            B.box((0, Y0 + 0.5, 6.5), (16, 0.3, 5.0), M("#1f4a36", 0.9)); B.box((0, Y0 + 0.62, 4.0), (16.4, 0.3, 0.3), M("#c9b48f"))
            B.box((13, Y0 + 0.6, 6.6), (2.6, 0.2, 3.6), M("#d93636", 0.7)); B.box((13, Y0 + 0.75, 6.6), (1.6, 0.1, 2.4), M("#ffffff", 0.7))
            for r in range(3):
                for c in range(4):
                    W.desk(B, -12 + c * 8, -4 + r * 6, -1)
            W.desk(B, 0, Y0 + 4, 1)
        elif kind == "shop":
            W.counter(B, 0, Y0 + 3, 20, "#8a5a3a", "#efe7da"); W.shelf(B, -14, Y0 + 1.2, 8, 9); W.shelf(B, 14, Y0 + 1.2, 8, 9)
            for x in (-10, 10):
                W.table(B, x, 4, 6, 3, 2.2)
        elif kind == "office":
            for x in (-12, 0, 12):
                W.desk(B, x, -2, 1, "#8d8f98")
            W.shelf(B, -16, Y0 + 1.2, 6, 9); W.plant(B, 16, Y0 + 2, 1.4); W.rug(B, 0, 6, 14, 6, "#3d4452", "#8d8f98")
        elif kind == "cafe":
            for x in (-14, -4, 6, 16):
                W.table(B, x, 0, 4.4, 4.4, 2.4, "#e0cfa8"); W.chair(B, x - 3.0, 0, 1); W.chair(B, x + 3.0, 0, -1)
            W.counter(B, 0, Y0 + 2.5, 22, "#4a2f20", "#e0cfa8"); W.shelf(B, -14, Y0 + 1.2, 8, 9)
        elif kind == "hospital":
            for x in (-12, 4):
                B.box((x, -4, 1.4), (6, 10, 1.4), M("#ffffff", 0.5)); B.box((x, -9.4, 2.6), (6, 0.4, 2.4), M("#bfe3ff", 0.4))
            B.box((14, Y0 + 1.5, 2.4), (6, 2.4, 4.8), M("#7fb3d5", 0.5)); B.box((-2, Y0 + 0.6, 6), (3.2, 0.2, 3.2), M("#d93636", 0.5))
        elif kind == "garage":
            W.car(B, 0, -2, 90, R.choice(W.CARS), R); W.shelf(B, -15, Y0 + 1.2, 8, 9, ("#f2c230", "#d93636", "#2f6fdb", "#8a8f9c")); B.box((12, Y0 + 2, 1.6), (8, 3, 3.2), M("#d93636", 0.5))
        elif kind == "mosque_hall":
            B.box((0, 0, 0.12), (30, 18, 0.1), M("#a8322d", 0.9))
            for k in range(-3, 4):
                B.box((k * 4, 0, 0.2), (2.6, 16, 0.08), M("#d8c9a8", 0.9))
            for x in (-16, 16):
                B.cone((x, Y0 + 3, 0.0), 1.4, 1.4, 9, M("#f3efe6", 0.8), 12)
            B.box((0, Y0 + 1.5, 4.6), (4.6, 1.2, 9.2), M("#e8dcc0", 0.8)); B.box((0, Y0 + 2.2, 7.0), (3.0, 0.2, 4.0), M("#4c9a8a", 0.5))
        elif kind == "bedroom_parents":
            W.bed(B, 0, Y0 + 6.5, "#8e6bbf"); W.shelf(B, -16, Y0 + 1.2, 6, 9); W.plant(B, 15, Y0 + 2, 1.4); W.rug(B, 0, 4, 12, 6, "#8e6bbf", "#e8c040")
        elif kind == "bakery":
            W.counter(B, 0, Y0 + 3, 22, "#a8522d", "#fff0cf")
            for x in (-14, 14):
                W.shelf(B, x, Y0 + 1.2, 7, 9, ("#c9893a", "#e8c070", "#a8522d", "#fff0cf"))
            W.table(B, -8, 4, 4, 3, 2.2); W.table(B, 8, 4, 4, 3, 2.2)
        B.build()
    return f


for i, (k, use) in enumerate({
    "living": "family living room: sofa, TV, rug, talking on the sofa, movie night",
    "kitchen": "kitchen with a table: cooking, breakfast, mom and dad, fridge",
    "kids_room": "child's bedroom: bed, desk, toys, homework, night fears",
    "classroom_tr": "Turkish classroom: green board, flag, rows of desks, teacher desk",
    "shop": "small corner shop: counter, shelves, shopkeeper and customer",
    "office": "office room: desks and computers, boss, meeting",
    "cafe": "cafe / restaurant: tables, counter, waiter, date, friends",
    "hospital": "hospital room: beds, doctor, patient",
    "garage": "garage: car, tools shelf, dad fixing, hiding",
    "mosque_hall": "mosque prayer hall: carpet, columns, mihrab (respectful scenes only)",
    "bedroom_parents": "parents' bedroom: big bed, wardrobe, plant, secret talks",
    "bakery": "bakery / pastry shop: counter, bread shelves, baker",
}.items()):
    reg("room_" + k, use, "room", "wood" if k not in ("garage", "hospital") else "tile")(_interior(k, 40 + i))

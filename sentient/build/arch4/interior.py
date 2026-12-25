"""Rooms of generation 4: the people's own furniture, walls finished on the room's side, ceilings, curtains, and the things of a
life lying about - cups and plates on tables that can be picked up, a lamp by the bed, books, a clock, a cat's dish of an ashtray.

The rooms were laid out and proven walkable by the furnisher (structures/rooms.py): what stands on the floor stays where it is and
stays what it is to everybody (its anchor's kind, its stand point).  Here every piece becomes the kit's (world/kit.py) in the
style of the people and the class of the house; what is added stands on something, hangs on a wall or from a ceiling, or goes through
the furnisher's own flood fill, so nothing ever closes a way.
"""
import random

from ...world import blocks as B, kit as K
from ..blueprint import PH_FURNISH
from . import language as L, works

b = B.bid
N_, E_, S_, W_ = 0, 1, 2, 3
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
KID = B.KIT_ID
D = K.DYE_ID
M = K.MAT_ID
FOOD = {f[0]: i for i, f in enumerate(K.FOODS)}
DRINK = {f[0]: i for i, f in enumerate(K.DRINKS)}
GOOD = {g: i for i, g in enumerate(K.GOODS)}
WET = ("kitchen", "bath", "baths", "kitchen_pro", "surgery", "ward", "lab", "konbini")
RAW = ("barn", "warehouse", "loading", "machine_hall", "cells", "storage", "vault", "engine_bay", "android_works", "android_yard", "android_intake", "greenhouse", "house_vats", "house_intake",
       "house_hall", "house_records")
EAT = ("taproom", "restaurant", "cafe", "noodle", "dining", "living", "hall", "cottage", "unit", "lounge", "banquet", "kitchen")


def furnish(eng):
    rng = random.Random((int(eng.spec.get("seed", 1)) * 7919) ^ 0x4B17)
    st = eng.style.c
    eng.v = K.variant(st, eng.tier)
    eng.bp.phase = PH_FURNISH
    rooms = _rooms(eng)
    _translate(eng, rooms, rng)
    _finish(eng, rooms)
    for (k, y, plan, name, cells) in rooms:
        _dress_room(eng, rng, k, y, plan, name, cells)
    if eng.spec.get("made"):
        _made(eng, rooms)


# ================================================================================================ which room a cell belongs to
def _rooms(eng):
    out = []
    recs = {}
    for r in eng.bp.rooms:
        recs.setdefault((r.get("floor", 0), r["y"]), []).append(r)
    for (k, y, plan, rects) in getattr(eng, "layout", ()):
        lst = recs.get((k, y + 1), [])
        lst = sorted(lst, key=lambda r: (r["x1"] - r["x0"] + 1) * (r["z1"] - r["z0"] + 1))
        done = set()
        for r in lst:
            cells = {(x, z) for x in range(r["x0"], r["x1"] + 1) for z in range(r["z0"], r["z1"] + 1) if plan.get(x, z) in ("free", "res", "used") and (x, z) not in done}
            if cells:
                done |= cells
                out.append((k, y, plan, r["name"], cells))
        rest = {c for c, v in plan.cells.items() if v in ("free", "res", "used")} - done
        if rest:
            out.append((k, y, plan, "hall", rest))
    return out


def _room_at(rooms, x, y, z):
    for (k, yy, plan, name, cells) in rooms:
        if yy == y - 1 and (x, z) in cells:
            return name
    return "living"


# ================================================================================================ furniture of the house's own make
CHAIRS = {b("chair"), b("chair_fancy")}
LAMPS = {b("lantern"), b("hanging_lantern"), b("paper_lantern"), b("torch"), b("candle"), b("chandelier"), b("lamp_block"), b("led_panel")}


def _translate(eng, rooms, rng):
    bp, t, v, st = eng.bp, eng.tier, eng.v, eng.style.c
    bl = bp.blocks
    sid = eng.spec.get("store_id") or eng.arch.id
    from .facade import GOODS_OF
    goods = GOODS_OF.get(sid, GOOD["pots"])
    tech = eng.tech
    simple = {
        b("stool"): "stool", b("bar_stool"): "bar_stool", b("bench"): "bench", b("pew"): "settle", b("counter"): "counter", b("shop_counter"): "shop_bar", b("desk"): "desk",
        b("dresser"): "dresser", b("chest"): "trunk", b("barrel"): "cask", b("crate"): "crate", b("toilet"): "privy", b("outhouse_seat"): "privy", b("bathtub"): "tub",
        b("wash_tub"): "tub", b("throne"): "throne", b("target_dummy"): "training_post", b("trough"): "trough", b("chair"): "chair", b("chair_fancy"): "chair", b("well"): "well_head",
        b("vending_machine"): "vendor", b("fridge"): "icebox", b("lab_bench"): "workbench",
    }
    tall = {b("wardrobe"): "wardrobe", b("bookshelf"): "bookcase", b("clock"): "long_clock"}
    ids = {}
    seen = set()
    for (x, y, z), (bid, meta, ph) in sorted(bl.items(), key=lambda kv: kv[0]):
        if not bid or (x, y, z) in seen:
            continue
        f = meta & 3
        above = bl.get((x, y + 1, z))
        head = above is None or above[0] == 0                      # (room over it for a tall piece)
        if head and bl.get((x, y + 2, z), (0,))[0] and y + 2 <= y + 1:
            head = False
        behind = bl.get((x - NEIGH[f][0], y + 1, z - NEIGH[f][1]))
        glass = bool(behind and behind[0] and not B.OPAQUE[behind[0]])   # (a window behind it: nothing tall there)
        new = None
        if bid in simple:
            kind = simple[bid]
            if kind == "bench" and t >= 3 and _room_at(rooms, x, y, z) in ("lobby", "waiting", "lounge", "atrium"):
                kind = "sofa"
            if kind == "trunk" and t >= 2 and head and not glass and rng.random() < 0.45:
                kind = "cabinet"
            if kind in ("vendor", "icebox", "training_post", "throne", "well_head") and not head:
                kind = {"vendor": "goods_bin", "icebox": "crate", "training_post": "crate", "throne": "armchair", "well_head": "water_butt"}[kind]
            if kind == "crate" and rng.random() < 0.25:
                kind = "sacks"
            if kind == "cask" and rng.random() < 0.2:
                kind = "urn" if st in ("sun", "aurelian", "elder") else "basket" if t <= 1 else "cask"
            new = (kind, f, v if K.BY_KIND[kind]["vt"] == "style" else goods)
        elif bid in tall:
            kind = tall[bid]
            if not head or glass:
                kind = {"wardrobe": "dresser", "bookcase": "low_bookcase", "long_clock": "dresser"}[kind]
            new = (kind, f, v)
        elif bid == b("sofa"):
            kind = "sofa" if any(bl.get((x + dx, y, z + dz), (0,))[0] in (bid, KID["sofa"]) for dx, dz in NEIGH) else ("armchair" if rng.random() < 0.6 or t < 2 else "sofa")
            new = (kind, f, v)
        elif bid in (b("table"), b("table_fancy"), b("cafe_table")):
            joined = any(bl.get((x + dx, y, z + dz), (0,))[0] == bid for dx, dz in NEIGH)
            if bid == b("cafe_table"):
                kind = "round_table" if t >= 1 and not joined else "table"
            elif t >= 3 and _room_at(rooms, x, y, z) in EAT:
                kind = "cloth_table"
            else:
                kind = "table" if joined or rng.random() < 0.65 or t == 0 else "round_table"
            new = (kind, 0, v)
        elif bid == b("cash_register"):
            new = ("shop_bar", f, v)
            seen.add((x, y + 1, z))
            bl[(x, y + 1, z)] = (KID["till"], K.meta(f, v), PH_FURNISH)
        elif bid in (b("stove"),):
            new = ("range", f, v)
        elif bid == b("fireplace"):
            new = ("fireside", f, v)
        elif bid == b("sink"):
            new = ("kitchen_sink" if _room_at(rooms, x, y, z) in ("kitchen", "kitchen_pro", "cottage", "dining", "restaurant", "cafe", "noodle", "unit") else "basin", f, v)
        elif bid in (b("potted_plant"),):
            new = ("tall_plant" if head and t >= 2 and rng.random() < 0.5 else "plant", f, v)
        elif bid in (b("planter"), b("flower_box")):
            new = ("flower_tub", f, D[eng.scheme["flower"]])
        elif bid == b("goods_shelf"):
            new = ("display_shelf", f, goods) if head and not glass else ("goods_bin", f, goods)
        elif bid == b("display_case"):
            new = ("glass_case", f, GOOD["jewels"] if sid in ("jeweler", "boutique", "museum") else goods)
        elif bid == b("produce_crate"):
            new = ("goods_bin", f, GOOD["vegetables"] if rng.random() < 0.5 else GOOD["fruit"])
        elif bid == b("bread_crate"):
            new = ("goods_bin", f, GOOD["bread"])
        elif bid == b("painting"):
            new = ("picture", f, rng.randrange(25 if st not in ("meridian", "neo") else 31))
        elif bid in B.CARPET.values() or bid in B.RUG.values():
            new = ("rug", 0, v)
        elif bid in (b("lantern"), b("torch"), b("hanging_lantern"), b("paper_lantern"), b("chandelier"), b("candle")) and y > eng.base:
            new = _lamp(eng, bl, x, y, z, bid, f, rng)
        elif B.SHAPE[bid] == "bed" and bid != b("bedroll"):
            q = 1 + K.STYLE_ID[st] * 2 + (1 if t >= 3 else 0)
            ids[(x, y, z)] = (bid, (meta & 7) | (q << 3), ph)             # (a bed stays a bed: its people's frame, web/js/kit/old.js)
            continue
        elif B.IS_STATION[bid]:
            ids[(x, y, z)] = (bid, K.meta(f, v), ph)
            continue
        if new:
            kind, ff, vv = new
            ids[(x, y, z)] = (KID[kind], K.meta(ff, vv), ph)
    bl.update(ids)
    _rails(eng, bl)
    for a in bp.anchors:                                                   # what an anchor stands on is what stands there now
        if "block" in a:
            q = bl.get(tuple(a["pos"]))
            if q and q[0]:
                a["block"] = q[0]
        if a["kind"] == "seat" and a.get("block") in KID.values():
            a["h"] = B.SEAT[a["block"]]
    bp._ordered = None


def _rails(eng, bl):
    """The guard round a stairwell: a railing along the edge of the opening, in the people's own make."""
    st, t = eng.style.c, eng.tier
    if t >= 3 and st in ("aurelian", "elder", "iron", "sun"):
        kind, v = "balustrade", M[eng.scheme["trim"]]
    else:
        kind, v = "iron_rail", M[{"hearth": "oak", "frost": "pine", "verdant": "bamboo", "stone": "walnut", "sun": "cedar", "aurelian": "walnut", "iron": "cast_iron", "meridian": "steel",
                                  "neo": "black_lacquer", "ashen": "rust", "elder": "verdigris"}.get(st, "oak")]
    for s in getattr(eng, "stairs", ()):
        if s.get("kind") != "run":
            continue
        run = set(s["cells_lower"][:3])
        y = eng.slab_y(eng.wings[0], s["k"] + 1) + 1
        for (x, z) in s["cells_upper"]:
            q = bl.get((x, y, z))
            if (x, z) in s["cells_lower"] or not q or q[0] != eng.p["rail"]:
                continue
            for f, (dx, dz) in enumerate(NEIGH):
                if (x + dx, z + dz) in run:
                    bl[(x, y, z)] = (KID[kind], K.meta((f + 2) & 3, v), PH_FURNISH)
                    break


def _lamp(eng, bl, x, y, z, bid, f, rng):
    """A lamp of the house's own: on the wall it was fixed to, or hanging where it hung."""
    v, t = eng.v, eng.tier
    if bid == b("candle"):
        below = bl.get((x, y - 1, z))
        return ("candles", f, v) if below and below[0] and B.SOLID[below[0]] else None
    up = bl.get((x, y + 1, z))
    if up and up[0] and B.SOLID[up[0]] and bid != b("torch"):
        big = t >= 3 and eng.arch.role in ("civic", "temple", "home", "shop") and rng.random() < (0.8 if t >= 4 else 0.4)
        if eng.cult in ("meridian",) and eng.arch.role not in ("home",):
            return ("ceiling_light", 0, v)
        return ("chandelier" if big else "pendant", 0, v)
    if up and up[0] == b("chain"):
        return ("chandelier" if t >= 1 else "pendant", 0, v)
    back = bl.get((x - NEIGH[f][0], y, z - NEIGH[f][1]))
    if back and back[0] and B.SOLID[back[0]]:
        return ("sconce", f, v)
    return None


# ================================================================================================ walls and ceilings
def wall_finish(eng, name):
    t = eng.tier
    st = eng.style.c
    if name in RAW or eng.arch.role == "industry":
        return None
    if name in WET and (t >= 2 or eng.tech > 0.55):
        return "azulejo" if st == "sun" else "tile"
    if eng.arch.role == "temple":
        return {"hearth": "gilt" if t >= 3 else None, "iron": "gilt" if t >= 3 else None, "sun": "azulejo", "frost": "log", "verdant": "bamboo", "aurelian": "fresco", "meridian": "paint",
                "ashen": "ribs", "stone": "hall", "neo": "shoji", "elder": "jade"}.get(st)
    if name in ("throne", "ballroom", "banquet") and t >= 3:
        return L.WALLS[st][4]
    return L.WALLS[st][t]


def _finish(eng, rooms):
    """Every wall round a room is finished on the room's side, the slab over it has a ceiling."""
    bl = eng.bp.blocks
    ok = B.FINISHABLE
    st, t = eng.style.c, eng.tier
    _inner(eng, rooms)
    for (k, y, plan, name, cells) in rooms:
        fin = wall_finish(eng, name)
        tall = any((c in wg.cells and wg.h >= 7) for wg in eng.wings for c in list(cells)[:1])
        ceil = L.CEILS[st][t] if name not in RAW or name == "storage" else None
        if name in WET and ceil:
            ceil = "panels" if eng.tech > 0.6 else "plaster"
        if tall and eng.arch.role in ("temple", "civic") and t >= 2:
            ceil = {"meridian": "panels", "neo": "slats"}.get(st, "vault" if t >= 3 else ceil)
        h = 7 if tall else 3
        for (x, z) in cells:
            if fin:
                for f, (dx, dz) in enumerate(NEIGH):
                    if (x + dx, z + dz) in cells:
                        continue
                    for yy in range(y + 1, y + h + 1):
                        v = bl.get((x + dx, yy, z + dz))
                        if v and v[0] and ok[v[0]] and v[1] == 0:
                            part = 0 if yy == y + 1 else 2 if yy == y + h else 1
                            bl[(x + dx, yy, z + dz)] = (v[0], K.finish((f + 2) & 3, fin, part), v[2])
            if ceil:
                v = bl.get((x, y + h + 1, z))
                if v and v[0] and ok[v[0]] and v[1] == 0:
                    bl[(x, y + h + 1, z)] = (v[0], K.ceiling(ceil), v[2])
    eng.bp._ordered = None


def _inner(eng, rooms):
    """Walls that have a room on either side and see no daylight are inner walls (plastered, finished all round); floors under
    doorways are floors."""
    bp = eng.bp
    bl = bp.blocks
    paper = b("paper_screen")
    floor_of = {}
    for (k, y, plan, name, cells) in rooms:
        for c in cells:
            floor_of.setdefault((y, c), True)
    for (k, y, plan, name, cells) in rooms:
        h = 7 if any((c in wg.cells and wg.h >= 7) for wg in eng.wings for c in list(cells)[:1]) else 3
        for (x, z) in cells:
            for f, (dx, dz) in enumerate(NEIGH):
                wx, wz = x + dx, z + dz
                if (wx, wz) in cells:
                    continue
                out = eng.outside_at((wx, wz), y + 2) or any(eng.outside_at((wx + ax, wz + az), y + 2) for ax, az in NEIGH)
                under = bl.get((wx, y + 1, wz))
                if under is None or under[0] == 0 or B.SHAPE[under[0]] == "door":
                    v = bl.get((wx, y, wz))
                    here = bl.get((x, y, z))
                    if v and here and B.SHAPE[v[0]] == "cube" and B.SHAPE[here[0]] == "cube" and B.SOLID[here[0]] and not out:
                        bl[(wx, y, wz)] = (here[0], v[1], v[2])
                if out:
                    continue
                for yy in range(y + 1, y + h + 1):
                    v = bl.get((wx, yy, wz))
                    if v and v[0] and v[0] != paper and B.SHAPE[v[0]] == "cube" and B.FINISHABLE[v[0]] and v[0] != B.INNER_WALL:
                        bl[(wx, yy, wz)] = (B.INNER_WALL, 0, v[2])


# ================================================================================================ the things of a life
MEALS = {"hearth": ("stew", "bread", "apple_pie", "cheese_wheel", "baked_potato"), "iron": ("meat_pie", "stew", "sausage", "toast", "bread"), "sun": ("grapes", "melon_slice", "bread", "berries", "cooked_meat"),
         "frost": ("cooked_fish", "rye_bread", "stew", "cheese_wheel", "berries"), "verdant": ("pear", "berries", "mushroom_soup", "grapes", "cooked_fish"),
         "aurelian": ("grapes", "bread", "cheese_wheel", "pear", "cooked_fish"), "meridian": ("toast", "croissant", "ramen", "cake", "instant_noodles"), "ashen": ("canned_beans", "ration", "ration_paste", "burnt_toast"),
         "stone": ("cooked_meat", "ale", "mushroom_soup", "rye_bread", "cheese_wheel"), "neo": ("ramen", "onigiri", "cooked_fish", "instant_noodles"), "elder": ("honey_jar", "pear", "bread", "porridge")}
DRINKS = {"hearth": ("ale", "cider", "tea", "coffee"), "iron": ("coffee", "spirits", "ale", "tea"), "sun": ("wine", "tea", "juice", "coffee"), "frost": ("mead", "ale", "hot_cocoa"),
          "verdant": ("juice", "tea", "cider"), "aurelian": ("wine", "espresso", "water_flask"), "meridian": ("coffee", "latte", "water_flask", "juice"), "ashen": ("spirits", "water_flask", "coffee"),
          "stone": ("ale", "mead", "spirits"), "neo": ("tea", "bottled_tea", "coffee", "spirits"), "elder": ("tea", "wine", "water_flask")}
FLAT_TOPS = ("table", "round_table", "low_table", "side_table", "cloth_table", "desk", "counter", "dresser", "low_bookcase", "shop_bar", "workbench", "parasol_table")
TOPS = {KID[k] for k in FLAT_TOPS}


class Room:
    """One room while it is being dressed: what is free on its walls, its floor, its tables."""

    def __init__(self, eng, rng, k, y, plan, name, cells):
        self.eng, self.rng, self.k, self.y, self.plan, self.name, self.cells = eng, rng, k, y, plan, name, cells
        self.bl = eng.bp.blocks
        self.area = len(cells)
        self.walls = []                                # (x, z, f): a cell of the room and the wall in direction f beside it
        for (x, z) in sorted(cells):
            for f, (dx, dz) in enumerate(NEIGH):
                if (x + dx, z + dz) not in cells:
                    self.walls.append((x, z, f))
        rng.shuffle(self.walls)
        self.stairs = {(x, z) for (x, kk, z) in eng.stair_cells if kk == k}

    def get(self, x, y, z):
        v = self.bl.get((x, y, z))
        return v[0] if v else 0

    def set(self, x, y, z, kind, f, v=None):
        d = K.BY_KIND[kind]
        if v is None:
            v = self.eng.v if d["vt"] == "style" else 0
        self.bl[(x, y, z)] = (KID[kind], K.meta(f, v), PH_FURNISH)

    def solid(self, x, y, z):
        v = self.get(x, y, z)
        return bool(v) and B.OPAQUE[v] and B.SHAPE[v] in ("cube",)

    def hang(self, kind, h=2, v=None, n=1, over=None, cond=None):
        """n pieces on the room's walls, h above its floor, facing into it."""
        d = K.BY_KIND[kind]
        out = 0
        for (x, z, f) in self.walls:
            if out >= n:
                break
            y = self.y + h
            if self.get(x, y, z) or not self.solid(x + NEIGH[f][0], y, z + NEIGH[f][1]) or (x, z) in self.stairs:
                continue
            if d["tall"] and (self.get(x, y + 1, z) or not self.solid(x + NEIGH[f][0], y + 1, z + NEIGH[f][1])):
                continue
            under = self.get(x, y - 1, z)
            if under and B.TALL[under]:
                continue
            if over is not None and not (under and under in over):
                continue
            if over is None and h == 2 and under and B.SHAPE[under] == "door":
                continue
            if any(B.SHAPE[self.get(x + NEIGH[f][0], yy, z + NEIGH[f][1])] == "door" for yy in (self.y + 1, self.y + 2)) or cond and not cond(x, z, f):
                continue
            self.set(x, y, z, kind, (f + 2) & 3, v)
            out += 1
        return out

    def stand(self, kind, n=1, v=None, need=False):
        """n pieces on the floor against the walls, where they are in nobody's way."""
        d = K.BY_KIND[kind]
        out = 0
        before = None
        for (x, z, f) in self.walls:
            if out >= n:
                break
            if not self.plan.free(x, z) or self.get(x, self.y + 1, z) or (x, z) in self.stairs:
                continue
            wall = self.get(x + NEIGH[f][0], self.y + 2, z + NEIGH[f][1])
            if not self.solid(x + NEIGH[f][0], self.y + 1, z + NEIGH[f][1]):
                continue
            if d["tall"] and (self.get(x, self.y + 2, z) or (wall and not B.OPAQUE[wall])):
                continue
            before = before or self.plan.reach()
            if not self.eng._fits(self.plan, before, [(x, z)]):
                continue
            self.plan.mark(x, z, "used")
            before = None
            self.set(x, self.y + 1, z, kind, (f + 2) & 3, v)
            out += 1
        return out

    def tops(self):
        """Clear surfaces things can be set down on: (x, z, block id, facing)."""
        out = []
        for (x, z) in sorted(self.cells):
            v = self.bl.get((x, self.y + 1, z))
            if v and v[0] in TOPS and not self.get(x, self.y + 2, z):
                out.append((x, z, v[0], v[1] & 3))
        self.rng.shuffle(out)
        return out

    def ceiling_free(self, x, z, h=3):
        return not self.get(x, self.y + h, z) and self.solid(x, self.y + h + 1, z) and (x, z) not in self.stairs


def _dress_room(eng, rng, k, y, plan, name, cells):
    t, st = eng.tier, eng.style.c
    r = Room(eng, rng, k, y, plan, name, cells)
    if r.area < 3:
        return
    modern = eng.tech > 0.55
    home = eng.arch.role == "home" or name in ("bedroom", "living", "kitchen", "bath", "dining", "cottage", "unit", "suite")
    _curtains(r, home, t, st)
    _rug(r, name, t)
    fn = {"kitchen": _kitchen, "kitchen_pro": _kitchen, "bath": _bath, "baths": _bath, "bedroom": _bedroom, "suite": _bedroom, "inn": _bedroom, "guest": _bedroom, "living": _living, "hall": _hall,
          "lounge": _living, "dining": _living, "cottage": _cottage, "unit": _cottage, "office": _office, "boardroom": _office, "archive": _office, "study": _office, "library": _library,
          "classroom": _school, "lecture": _school, "taproom": _tavern, "restaurant": _tavern, "cafe": _tavern, "noodle": _tavern, "shop": _shop, "showroom": _shop, "bakery_shop": _shop, "market": _shop,
          "konbini": _shop, "salon": _shop, "workshop": _workshop, "studio": _workshop, "machine_hall": _works, "android_works": _works, "loading": _store, "storage": _store, "warehouse": _store,
          "pantry": _store, "vault": _store, "guardroom": _guard, "briefing": _guard, "armory": _guard, "barracks": _guard, "cells": _guard, "ward": _medical, "surgery": _medical, "lab": _medical,
          "nave": _temple, "chapel": _temple, "lobby": _lobby, "waiting": _lobby, "atrium": _lobby, "platform": _lobby, "gallery": _gallery, "arcade": _arcade, "gym": _guard, "server": _works,
          "control": _works, "throne": _hall, "ballroom": _hall, "chamber": _hall, "courtroom": _hall, "banking": _lobby, "trading": _lobby, "guild": _hall}.get(name)
    fn = works.ROOMS.get(name) or fn
    if fn:
        fn(r, t, st, modern)
    _lights(r, t, st)
    # what everybody hangs up, and the poor nothing
    if t >= 1 and name not in RAW and name not in WET:
        if r.area >= 9 and rng.random() < 0.7:
            r.hang("picture", 2, v=rng.randrange(25 if not modern else 31), n=1 + (t >= 3) + (r.area > 30))
        if t >= 2 and rng.random() < 0.3:
            r.hang("wall_clock", 2)


# ---- in a metropolis with a great works, what is made there of people has got about (androids/plant/stations2.py WARES; sim/made.py):
# room -> (piece, how likely, how many at most, from what class of house up)
MADE_IN = {
    "lobby": (("relief", .5, 2, 1), ("throat_organ", .18, 1, 2), ("quorum", .16, 1, 2)), "waiting": (("relief", .5, 1, 1), ("quorum", .2, 1, 2)), "atrium": (("throat_organ", .5, 1, 2), ("relief", .7, 3, 1)),
    "gallery": (("relief", .8, 3, 1), ("quorum", .3, 1, 2), ("throat_organ", .25, 1, 2)), "banking": (("quorum", .4, 1, 2), ("relief", .4, 2, 1)), "trading": (("quorum", .4, 1, 1),),
    "boardroom": (("relief", .5, 2, 1), ("quorum", .25, 1, 3)), "office": (("relief", .16, 1, 2), ("quorum", .05, 1, 3)), "study": (("relief", .2, 1, 2),),
    "living": (("relief", .1, 1, 2), ("throat_organ", .05, 1, 3)), "lounge": (("relief", .16, 1, 2), ("throat_organ", .08, 1, 3)), "suite": (("relief", .12, 1, 3),), "bedroom": (("relief", .04, 1, 2),),
    "hall": (("relief", .1, 1, 2),), "taproom": (("throat_organ", .2, 1, 1), ("relief", .15, 1, 1)), "restaurant": (("relief", .25, 2, 2), ("throat_organ", .15, 1, 2)), "arcade": (("throat_organ", .3, 1, 1),),
    "nave": (("throat_organ", .3, 1, 2),), "chapel": (("throat_organ", .25, 1, 2),), "ballroom": (("throat_organ", .5, 1, 2), ("relief", .5, 2, 2)), "throne": (("relief", .7, 3, 2),),
    "guardroom": (("grasp_rail", .5, 2, 0),), "cells": (("grasp_rail", .7, 2, 0),), "vault": (("grasp_rail", .7, 2, 1),), "briefing": (("quorum", .3, 1, 1),),
    "machine_hall": (("gait_engine", .35, 1, 0),), "android_works": (("gait_engine", .5, 1, 0),), "workshop": (("gait_engine", .12, 1, 1),), "server": (("quorum", .3, 1, 1), ("gait_engine", .3, 1, 1)),
    "control": (("quorum", .3, 1, 1),), "android_showroom": (("gait_engine", .6, 1, 0), ("relief", .4, 1, 0)), "showroom": (("relief", .15, 1, 2),), "ward": (("quorum", .06, 1, 2),),
}


def _made(eng, rooms):
    """(with dice of its own: whatever else stands in the house is what stood there without)"""
    rng = random.Random((int(eng.spec.get("seed", 1)) * 6151) ^ 0x3ADE)
    left = {"relief": 6, "throat_organ": 1, "quorum": 1, "grasp_rail": 4, "gait_engine": 1}
    for (k, y, plan, name, cells) in rooms:
        for kind, p, n, least in MADE_IN.get(name, ()):
            if left[kind] <= 0 or eng.tier < least or rng.random() >= p:
                continue
            r = Room(eng, rng, k, y, plan, name, cells)
            if r.area < 6:
                continue
            n = min(left[kind], rng.randint(1, n))
            if kind == "relief":
                got = sum(r.hang("relief", 2, v=rng.randrange(12)) for _ in range(n))
            else:
                got = r.stand(kind, n, v=0)
            left[kind] -= got


def _curtains(r, home, t, st):
    if t < 1 or not home or st in ("neo", "ashen", "elder"):
        return
    dye = D[r.eng.scheme["dye"]] if r.rng.random() < 0.6 else D[("cream", "olive", "crimson", "blue", "green")[r.rng.randrange(5)]]
    for (x, z, f) in r.walls:
        for h in (2, 3):
            v = r.get(x + NEIGH[f][0], r.y + h, z + NEIGH[f][1])
            under = r.get(x, r.y + h - 1, z)
            if v and B.IS_KIT[v] and "window" in B.BLOCKS[v]["tags"] and not r.get(x, r.y + h, z) and not (under and B.TALL[under]):
                r.set(x, r.y + h, z, "curtain", (f + 2) & 3, dye)


def _rug(r, name, t):
    if t < 1 or name in RAW or name in WET or r.area < 9 or name in ("shop", "showroom", "workshop", "classroom", "nave"):
        return
    xs = [c[0] for c in r.cells]
    zs = [c[1] for c in r.cells]
    cx, cz = (min(xs) + max(xs)) // 2, (min(zs) + max(zs)) // 2
    w, d = (2, 1) if (max(xs) - min(xs)) >= (max(zs) - min(zs)) else (1, 2)
    if t >= 3 and r.area > 24:
        w, d = w + 1, d + 1
    for x in range(cx - w + 1, cx + w + 1):
        for z in range(cz - d + 1, cz + d + 1):
            if (x, z) in r.cells and not r.get(x, r.y + 1, z) and (x, z) not in r.stairs and r.solid(x, r.y, z):
                r.set(x, r.y + 1, z, "rug", 0)


def _lights(r, t, st):
    """More light where a room is large: on its walls, and lamps on its tables."""
    if r.name in RAW:
        return
    if t >= 1 and r.area >= 16:
        r.hang("sconce", 2, n=1 + r.area // 40)
    if t >= 2 and r.name in ("living", "lounge", "suite", "bedroom", "lobby", "office") and r.rng.random() < 0.6:
        r.stand("floor_lamp", 1)


def _lay(r, x, z, kind, f, v=None):
    r.set(x, r.y + 2, z, kind, f, v)


def _table_things(r, t, st, meals=0.5, extra=("candles", "vase", "fruit_bowl", "books")):
    rng = r.rng
    for (x, z, bid, f) in r.tops():
        kind = B.BLOCKS[bid]["kit"]
        if kind in ("table", "round_table", "cloth_table", "low_table"):
            q = rng.random()
            if q < meals:
                if rng.random() < 0.55:
                    m = [i for i in MEALS[st] if i in FOOD]
                    _lay(r, x, z, "dish", rng.randrange(4), FOOD[rng.choice(m)])
                else:
                    _lay(r, x, z, "drink", rng.randrange(4), DRINK[rng.choice(DRINKS[st])])
            elif q < meals + 0.3:
                k = rng.choice(extra)
                if k == "candles" and t < 1:
                    k = "candles"
                _lay(r, x, z, k, rng.randrange(4), D[r.eng.scheme["flower"]] if k == "vase" else rng.randrange(8) if k == "books" else None)
            elif q < meals + 0.38:
                _lay(r, x, z, rng.choice(("dish_empty", "cup_empty")), rng.randrange(4))


def _living(r, t, st, modern):
    rng = r.rng
    if t >= 1:
        r.stand("bookcase" if t >= 2 else "low_bookcase", 1 + (r.area > 22))
        r.stand("armchair", 1 if r.area >= 14 else 0)
        r.stand("side_table", 1)
    if modern and t >= 1 and st not in ("elder", "verdant") and r.area >= 12:
        r.stand("viewer", 1)
    elif t >= 2 and rng.random() < 0.5:
        r.stand(rng.choice(("instrument", "globe", "birdcage", "aquarium", "long_clock", "spinning_wheel", "easel")), 1, v=rng.randrange(25) if False else None)
    if t >= 3 and r.area >= 24 and rng.random() < 0.5:
        r.stand("piano", 1)
    if rng.random() < 0.3:
        r.stand("tall_plant" if t >= 1 else "basket", 1)
    if rng.random() < 0.18:
        r.stand("toy_box", 1)
    if t >= 1 and rng.random() < 0.3:
        r.hang({"frost": "trophy", "hearth": "trophy", "stone": "weapon_rack", "sun": "wall_hanging", "elder": "wall_hanging", "iron": "trophy"}.get(st, "mirror"), 2)
    if t >= 1 and rng.random() < 0.35:
        r.stand("house_shrine" if st in ("neo", "elder", "sun", "verdant") else "coat_stand", 1)
    _table_things(r, t, st, 0.45, ("candles", "vase", "fruit_bowl", "books", "tea_set", "board_game", "newspaper", "table_lamp"))
    _small(r, t, st, modern)


def _small(r, t, st, modern):
    """On side tables, dressers and desks."""
    rng = r.rng
    for (x, z, bid, f) in r.tops():
        kind = B.BLOCKS[bid]["kit"]
        if kind == "side_table":
            _lay(r, x, z, rng.choice(("table_lamp", "table_lamp", "books", "vase", "music_player" if t >= 2 else "candles")), f, rng.randrange(8) if False else None)
        elif kind in ("dresser", "low_bookcase") and rng.random() < 0.75:
            k = rng.choice(("table_lamp", "vase", "books", "candles", "tea_set", "telephone" if modern else "candles", "music_player" if t >= 2 else "books"))
            _lay(r, x, z, k, f, D[r.eng.scheme["flower"]] if k == "vase" else rng.randrange(8) if k == "books" else None)
        elif kind == "desk":
            k = rng.choice(("writing_set", "typewriter" if t >= 1 else "writing_set", "books", "table_lamp"))
            _lay(r, x, z, k, f, rng.randrange(8) if k == "books" else None)


def _kitchen(r, t, st, modern):
    rng = r.rng
    if t >= 1:
        r.stand("counter", 2 if r.area >= 12 else 1)
        r.stand("larder" if t < 3 else "cabinet", 1, v=GOOD["jars"] if t < 3 else None)
    if modern and t >= 1:
        r.stand("icebox", 1)
    if t >= 1 and st in ("hearth", "iron", "aurelian", "frost") and r.area >= 6:
        for (x, z) in sorted(r.cells):
            if r.get(x, r.y + 1, z) in (KID["range"], KID["table"]) and r.ceiling_free(x, z):
                r.set(x, r.y + 3, z, "pot_rack", 0)
                break
    r.hang("spice_rack", 2, n=1)
    r.hang("wall_cabinet", 3, n=2 if t >= 2 else 1, over=None)
    if t <= 1:
        r.stand("sacks", 1)
    for (x, z, bid, f) in r.tops():
        kind = B.BLOCKS[bid]["kit"]
        if kind == "counter":
            _lay(r, x, z, rng.choice(("cutting_board", "kettle", "coffee_maker" if modern else "bottles", "fruit_bowl", "dish")), f, None if True else 0)
            v = r.bl[(x, r.y + 2, z)]
            if v[0] == KID["dish"]:
                r.bl[(x, r.y + 2, z)] = (v[0], K.meta(f, FOOD[rng.choice([i for i in MEALS[st] if i in FOOD])]), v[2])
    _table_things(r, t, st, 0.6)


def _bath(r, t, st, modern):
    r.hang("mirror", 2, over={KID["basin"]})
    r.hang("towel_rail", 2, n=1 + (t >= 2))
    if modern and t >= 1:
        r.stand("shower" if t >= 2 else "washer", 1)
    elif t <= 1:
        r.stand("washer", 1)
    r.stand("waste_bin" if modern else "basket", 1)


def _bedroom(r, t, st, modern):
    rng = r.rng
    if t >= 1:
        r.stand("side_table", 1 + (t >= 2))
        r.stand("wardrobe" if t >= 1 else "trunk", 1)
    if t >= 2:
        r.stand("vanity", 1 if r.area >= 10 else 0)
        r.stand("armchair" if t >= 3 else "chair", 1 if r.area >= 14 else 0)
    if rng.random() < 0.15 and r.area >= 12:
        r.stand("crib", 1)
    if t >= 1:
        r.hang("mirror", 2, n=1 if rng.random() < 0.5 else 0)
    if rng.random() < 0.3 and t >= 1:
        r.stand("folding_screen" if st in ("neo", "elder", "sun") else "coat_stand", 1)
    _small(r, t, st, modern)


def _cottage(r, t, st, modern):
    r.stand("cabinet" if t else "crate", 1)
    r.hang("wall_shelf", 2, v=GOOD["crockery"], n=1)
    r.hang("tool_rack" if st != "frost" else "trophy", 2, n=1 if r.rng.random() < 0.6 else 0)
    r.stand("sacks" if t == 0 else "low_bookcase", 1)
    if t == 0:
        r.stand("water_butt", 1)
    for (x, z) in sorted(r.cells):
        if t <= 1 and r.rng.random() < 0.05 and r.ceiling_free(x, z):
            r.set(x, r.y + 3, z, "hanging_goods", 0, GOOD["herbs"] if r.rng.random() < 0.5 else GOOD["meat"])
    _table_things(r, t, st, 0.6)
    _small(r, t, st, modern)


def _office(r, t, st, modern):
    r.stand("filing_cabinet" if modern or st in ("iron", "meridian") else "cabinet", 1 + (r.area > 20))
    r.stand("bookcase", 1 + (r.area > 24))
    r.stand("desk", 1)
    r.stand("waste_bin", 1)
    if t >= 3:
        r.stand("safe", 1)
        r.stand("globe", 1 if r.rng.random() < 0.5 else 0)
    r.hang("picture", 2, v=15, n=1 if r.rng.random() < 0.5 else 0)
    _small(r, t, st, modern)
    _table_things(r, t, st, 0.25, ("books", "writing_set", "newspaper", "telephone" if modern else "candles"))


def _library(r, t, st, modern):
    r.stand("bookcase", 4 + r.area // 14)
    r.stand("globe", 1)
    r.stand("armchair", 1 + (r.area > 40))
    if t >= 2:
        r.stand("telescope", 1 if r.rng.random() < 0.4 else 0)
        r.stand("bust", 1 + (r.area > 40))
    for (x, z, bid, f) in r.tops():
        _lay(r, x, z, r.rng.choice(("books", "books", "table_lamp", "writing_set")), f, r.rng.randrange(8) if False else None)


def _school(r, t, st, modern):
    r.stand("bookcase", 1 + (r.area > 30))
    r.stand("globe", 1)
    r.hang("picture", 2, v=15, n=1)
    r.hang("picture", 2, v=17, n=1)
    for (x, z, bid, f) in r.tops():
        if r.rng.random() < 0.5:
            _lay(r, x, z, r.rng.choice(("writing_set", "books")), f)


def _tavern(r, t, st, modern):
    rng = r.rng
    if r.name == "taproom":
        r.stand("cask", 2)
        r.hang("dartboard", 2)
        r.hang("trophy", 2, n=1 if rng.random() < 0.7 else 0)
        r.stand("piano" if t >= 2 else "instrument", 1 if rng.random() < 0.6 else 0)
        if r.area >= 60 and t >= 2:
            r.stand("play_cabinet" if modern else "coat_stand", 1)
    else:
        r.hang("price_board", 3, n=1)
        r.stand("tall_plant", 1 + (r.area > 30))
        r.stand("coat_stand", 1 if t >= 2 else 0)
        if modern and rng.random() < 0.4:
            r.stand("vendor", 1)
    _table_things(r, t, st, 0.8, ("candles", "bottles", "place_setting", "vase", "tea_set" if st in ("neo", "elder", "sun") else "bottles"))
    for (x, z, bid, f) in r.tops():
        if B.BLOCKS[bid]["kit"] == "shop_bar" and rng.random() < 0.7:
            k = rng.choice(("bottles", "drink", "coffee_maker" if r.name == "cafe" else "drink", "dish"))
            _lay(r, x, z, k, f, DRINK[rng.choice(DRINKS[st])] if k == "drink" else FOOD[rng.choice([i for i in MEALS[st] if i in FOOD])] if k == "dish" else None)


def _shop(r, t, st, modern):
    from .facade import GOODS_OF
    rng, eng = r.rng, r.eng
    sid = eng.spec.get("store_id") or eng.arch.id
    g = GOODS_OF.get(sid, GOOD["pots"])
    n = max(1, r.area // 12)
    r.stand("display_shelf", n, v=g)
    if sid in ("clothier", "boutique", "department_store", "weavery"):
        r.stand("clothes_rail", 2)
        r.stand("mannequin", 2, v=rng.randrange(20))
        r.stand("mirror" if False else "folding_screen", 1)
    elif sid in ("furniture", "carpentry"):
        r.stand("armchair", 1)
    else:
        r.stand("glass_case" if t >= 2 else "goods_bin", 1 + (r.area > 30), v=g)
    r.hang("wall_shelf", 2, v=g, n=2)
    r.hang("price_board", 3, n=1)
    for (x, z) in sorted(r.cells):
        if g in (GOOD["meat"], GOOD["herbs"], GOOD["pots"], GOOD["limbs"], GOOD["fish"], GOOD["gears"], GOOD["candles"], GOOD["cloth"]) and rng.random() < 0.09 and r.ceiling_free(x, z):
            r.set(x, r.y + 3, z, "hanging_goods", 0, g)
    if modern and r.area >= 30:
        r.stand("vendor", 1)
    tops = [q for q in r.tops() if B.BLOCKS[q[2]]["kit"] == "shop_bar"]
    if tops and not any(r.get(x, r.y + 2, z) == KID["till"] for (x, z) in r.cells):
        x, z, bid, f = tops.pop()
        _lay(r, x, z, "till", f)
    if tops:
        x, z, bid, f = tops.pop()
        _lay(r, x, z, "scales" if rng.random() < 0.6 else "vase", f, None if rng.random() < 2 else 0)


def _workshop(r, t, st, modern):
    r.hang("tool_rack", 2, n=2)
    r.stand("workbench", 1 + (r.area > 24))
    r.stand("crate", 1)
    r.hang("gear_train" if modern or st == "iron" else "wall_shelf", 2, v=None if modern or st == "iron" else GOOD["tools"], n=1)
    if r.area >= 20 and st in ("iron", "meridian", "ashen", "stone"):
        r.stand("pressure_tank", 1)
    for (x, z, bid, f) in r.tops():
        if r.rng.random() < 0.4:
            _lay(r, x, z, r.rng.choice(("scales", "books", "candles")), f)


def _works(r, t, st, modern):
    r.stand("beam_engine", 1 + (r.area > 50))
    r.stand("pressure_tank", 1 + (r.area > 40))
    r.hang("gauges", 2, n=2)
    r.hang("valve", 2, n=1)
    r.hang("vent_fan", 3, n=2)
    r.hang("alarm_lamp", 3, n=1)
    if modern:
        r.stand("work_arm", 1 + (r.area > 50))
    for (x, z) in sorted(r.cells):
        if r.rng.random() < 0.03 and r.ceiling_free(x, z, 3):
            r.set(x, r.y + 3, z, "chain_hook", 0, r.rng.choice((0, 7, 9, 11)))


def _store(r, t, st, modern):
    r.stand("crate", 1 + r.area // 14)
    r.stand("cask", r.area // 16)
    r.stand("sacks", 1)
    if r.name == "vault":
        r.stand("safe", 2)
    if t >= 1 and r.area >= 8:
        r.stand("display_shelf", 1, v=GOOD["jars"])


def _guard(r, t, st, modern):
    if r.name in ("cells",):
        r.stand("waste_bin", 1)
        return
    r.hang("weapon_rack", 2, n=2)
    r.stand("locker" if modern or st in ("iron", "meridian", "ashen") else "cabinet", 2)
    r.stand("training_post", 1 if r.area >= 20 else 0)
    r.hang("picture", 2, v=27, n=1)
    _small(r, t, st, modern)
    _table_things(r, t, st, 0.35, ("board_game", "newspaper", "candles", "books"))


def _medical(r, t, st, modern):
    r.stand("medicine_shelf", 1 + (r.area > 24))
    if r.name != "lab":
        r.stand("sick_bed", 1)
        r.stand("drip_stand", 1 + (r.area > 24))
    r.hang("light_box", 2, n=1 if modern else 0, v=1)
    r.hang("picture", 2, v=17, n=1)
    r.stand("waste_bin", 1)
    for (x, z, bid, f) in r.tops():
        if r.rng.random() < 0.6:
            _lay(r, x, z, "instrument_tray", f)


def _temple(r, t, st, modern):
    r.stand("candle_stand", 2 + r.area // 40)
    r.hang("wall_hanging", 2, n=2 + (r.area > 60))
    if t >= 2:
        r.stand("bust" if st in ("aurelian", "iron", "elder") else "fire_bowl", 1)


def _lobby(r, t, st, modern):
    r.stand("tall_plant", 1 + (r.area > 40))
    r.stand("bust" if t >= 3 and st not in ("neo",) else "sofa", 1)
    r.hang("wall_clock", 3, n=1)
    r.hang("picture", 2, v=r.rng.randrange(25), n=1 + (r.area > 40))
    tops = r.tops()
    for (x, z, bid, f) in tops[:3]:
        _lay(r, x, z, r.rng.choice(("writing_set", "table_lamp", "telephone" if modern else "books", "vase")), f)
    if t >= 2 and r.area >= 24:
        for (x, z, f) in r.walls[:40]:
            if r.plan.free(x, z) and r.rng.random() < 0.1 and r.eng._fits(r.plan, r.plan.reach(), [(x, z)]) and not r.get(x, r.y + 1, z):
                r.plan.mark(x, z, "used")
                r.set(x, r.y + 1, z, "rope_post", 0)


def _hall(r, t, st, modern):
    if r.name in ("throne", "chamber", "courtroom", "ballroom") or r.area > 30:
        r.hang("wall_hanging", 2, n=2 + (r.area > 50))
        r.stand("bust" if t >= 2 else "candle_stand", 1 + (r.area > 50))
        r.stand("candle_stand" if not modern else "floor_lamp", 1 + (r.area > 40))
    else:
        r.stand("coat_stand", 1)
        r.stand("long_clock" if t >= 2 else "low_bookcase", 1)
    _table_things(r, t, st, 0.5, ("candles", "fruit_bowl", "vase", "books"))
    _small(r, t, st, modern)


def _gallery(r, t, st, modern):
    r.hang("picture", 2, v=None, n=0)
    for i in range(3 + r.area // 14):
        r.hang("picture", 2, v=r.rng.randrange(25))
    r.stand("bust", 2)
    r.stand("glass_case", 1 + (r.area > 30), v=GOOD["jewels"])
    r.stand("rope_post", 2)


def _arcade(r, t, st, modern):
    r.stand("play_cabinet", 2 + r.area // 14)
    r.stand("vendor", 1)
    r.hang("neon_tube", 3, v=M["neon_pink"], n=2)
    if r.area >= 40:
        r.stand("billiards", 1)

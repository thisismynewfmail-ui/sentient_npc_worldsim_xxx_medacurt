"""A place, as whoever keeps it sees it: what there is in it to look after, how it stands, and what has been done to it.

Nothing here is a timetable.  A shelf gathers dust, a counter gets sticky, chairs are left anyhow - sooner where people are about -
and the *need* of each thing is simply how long it has been (`Place.need`).  What lies on the floor is what really lies there
(sim/entities.py); a hole is the block somebody really took out, what is in the way is the block somebody really put there
(`broken`, `put`); a visitor is whoever is really standing in it.  duty.py weighs all that against who is looking, and what comes
out on top is what gets done.

A place is a building; or, for one told to stay about a spot in the open - or that merely finds itself somewhere - the ground round
it.  It is read off the blocks themselves, and again when they change: a bookshelf the player sets up in the library is dusted with
the others, and one that is taken out leaves somebody standing there with a duster.

People leave things about (`people_leave`): somebody who has sat reading gets up and the book stays on the table; a drinker leaves a
cup.  More comes in than anybody watches (`ARRIVES`: the box by the library's door).  All of it is real: it can be picked up by
whoever gets to it first.
"""
import math
import random

from ..core import turns as TURNS
from ..core.rng import hash64
from ..items import items as I
from ..world import blocks as B
from ..world import names as NM
from ..world.chunk import H
from ..ai import nav
from . import HEAD, PART, is_android

HOUR = 50.0                    # a game hour in the clock's seconds
RESCAN = 45.0                  # a place is read again this often at the least (s)
OUT_R = 9                      # how far a place with no walls goes
MAX_SPOTS = 170
DUE = 1200.0 * 2.5             # a book lent is wanted back after two days and a half

# what a block is to somebody who keeps the place it is in
_BY_FURN = {"bookshelf": "shelf", "counter": "counter", "register": "counter", "desk": "desk", "lectern": "desk", "terminal": "desk", "table": "table", "seat": "seat",
            "bed": "bed", "storage": "store", "wardrobe": "robe", "sink": "sink", "bath": "sink", "stove": "stove", "fireplace": "hearth", "keg": "keg",
            "art": "decor", "altar": "decor", "decor": "decor", "trough": "trough", "water_source": "well", "vendor": "machine", "amount": "machine", "training": "bench"}
_PLANTS = ("potted_plant", "planter", "flower_box")
_DESKS = ("library_desk", "scribe_desk", "school_desk", "curator_desk", "ceo_desk", "noble_desk", "realtor_desk", "android_desk", "exchange_terminal", "cartographer_table")
_COUNTERS = ("tavern_bar", "teller_counter", "general_counter", "konbini_counter", "pawn_counter", "noodle_counter", "grocer_stall", "espresso_machine")
KIND = [None] * len(B.BLOCKS)
for _b in B.BLOCKS:
    _i, _n, _s = _b["id"], _b["name"], _b["shape"]
    _k = _BY_FURN.get(B.FURNITURE[_i])
    if _n in _PLANTS:
        _k = "plant"
    elif _n in _DESKS:
        _k = "desk"
    elif _n in _COUNTERS:
        _k = "counter"
    elif B.IS_STATION[_i]:
        _k = "bench"
    elif _s == "door":
        _k = "door"
    elif _s == "crop":
        _k = "crop"
    elif _k is None and B.LIGHT[_i] > 6 and "light" in _b["tags"] and not any(t in _b["tags"] for t in ("natural", "hollow", "ancient", "waypoint", "device")):
        _k = "lamp"
    KIND[_i] = _k
SPOT_IDS = frozenset(i for i, k in enumerate(KIND) if k is not None)
# how long until half of what there is to do about it has come back (clock seconds; a game hour is 50, a day 1200)
HALF = {"shelf": 620.0, "decor": 900.0, "counter": 240.0, "table": 300.0, "desk": 420.0, "seat": 380.0, "bed": 800.0, "lamp": 1300.0, "sink": 700.0, "stove": 420.0,
        "hearth": 460.0, "keg": 700.0, "plant": 900.0, "bench": 300.0, "store": 900.0, "robe": 1500.0, "door": 1400.0, "floor": 340.0, "trough": 700.0, "crop": 420.0,
        "machine": 1100.0, "well": 1500.0}
TRAFFIC = {"floor": 5.0, "seat": 5.0, "table": 4.0, "counter": 4.0, "door": 2.0}       # (so many times as fast with somebody at it)
WORDS = {"shelf": "shelves", "decor": "ornaments", "counter": "counter", "table": "tables", "desk": "desk", "seat": "chairs", "bed": "beds", "lamp": "lamps", "sink": "sink",
         "stove": "stove", "hearth": "fire", "keg": "barrels", "plant": "plants", "bench": "bench", "store": "stores", "robe": "wardrobe", "door": "door", "floor": "floor",
         "trough": "trough", "crop": "rows", "machine": "machine", "well": "water"}

# what comes in of its own accord while a place is open, by the work done there: (item, where it is left, every so many seconds, at most)
ARRIVES = {"library": (("book", ("counter", "desk", "table"), 75.0, 5),), "school": (("book", ("desk", "table", "seat"), 170.0, 3), ("paper", ("floor",), 260.0, 2)),
           "tavern": (("glass_goblet", ("table", "counter"), 110.0, 4), ("plate", ("table", "counter"), 190.0, 3)), "kitchen": (("plate", ("counter", "table", "sink"), 130.0, 4),),
           "clinic": (("cloth_linen", ("bed", "store"), 240.0, 2), ("bandage", ("floor", "bed"), 420.0, 1)), "hotel": (("cloth_linen", ("bed", "seat"), 260.0, 3), ("newspaper", ("seat", "table"), 320.0, 2)),
           "clerk": (("paper", ("desk", "counter"), 150.0, 4),), "shop": (("paper", ("floor", "counter"), 230.0, 3),), "museum": (("museum_ticket", ("floor",), 240.0, 3),),
           "maid": (("plate", ("table", "counter"), 330.0, 2), ("cloth_linen", ("bed", "seat", "floor"), 420.0, 2)), "stage": (("paper", ("floor", "seat"), 200.0, 4),),
           "porter": (("paper", ("floor",), 300.0, 2),), "forge": (("scrap_metal", ("floor",), 260.0, 3),), "laborer": (("scrap_metal", ("floor",), 300.0, 3),)}
# where a thing goes, first choice first
GOES = {"book": ("shelf", "desk", "store"), "book_blank": ("desk", "store"), "newspaper": ("desk", "table", "store"), "paper": ("desk", "store"), "note": ("desk", "store"), "letter": ("desk", "store"),
        "museum_ticket": ("desk", "store"), "plate": ("sink", "counter", "store"), "glass_goblet": ("sink", "keg", "counter", "store"), "glass_bottle": ("sink", "keg", "store"),
        "cloth_linen": ("bed", "robe", "store"), "bandage": ("store", "bench", "desk")}
LITTER = ("stick", "paper", "newspaper", "museum_ticket", "feather", "bone", "scrap_metal", "pebble")
TILE_KEEP = ("type", "station", "tier", "owner", "text", "by")
NICE = ("decor", "light", "seat", "knowledge", "beauty", "comfort", "flower", "rug", "luxury", "cozy", "holy")


def boxed(p, b, m=0.0):
    return b[0] - m <= p[0] <= b[3] + 1 + m and b[1] - m <= p[1] <= b[4] + 1 + m and b[2] - m <= p[2] <= b[5] + 1 + m


def make_book(rng, culture):
    """A book as a library has them: a title, a page of it."""
    topic = rng.choice(NM.BOOK_TOPICS)
    try:
        title = NM.book_title(rng, topic, culture)
    except Exception:
        title = "An Untitled Volume"
    page = rng.choice(["The first chapter is about rain, and so, as it turns out, are the others.", "Somebody has written 'no' in the margin of page forty, and underlined it.",
                       "It opens at the place where it was last closed. There is a pressed leaf there.", "The author thanks nobody.",
                       "Half of it is footnotes. The footnotes are better.", "'We were warned,' it begins, 'and we were busy.'",
                       "A list, mostly: what was carried out, what was left, who went back.", "It has been read in the bath."])
    return I.make("book", 1, name=title, text="%s\n\n%s" % (title, page), topic=topic)


class Place:
    def __init__(self, keep, key, e=None, at=None, saved=None):
        self.k, self.key, self.e = keep, key, e
        s = saved or {}
        self.last = dict(s.get("last") or {})                                            # spot id -> when it was last seen to
        self.holes = {tuple(c): h for c, h in s.get("holes") or ()}                       # cell -> [block, meta, when, who, tile]: what was taken out
        self.extra = {tuple(c): h for c, h in s.get("extra") or ()}                       # cell -> [block, when, who]: what was put there
        self.ok = {tuple(c) for c in s.get("ok") or ()}                                   # (and has been let be)
        self.books = list(s.get("books") or [])                                          # real ones, handed in and shelved
        self.loans = dict(s.get("loans") or {})                                          # who -> [title, when, reminded]
        self.at = tuple(at) if at else None
        self.spots, self.by = [], {}
        self.read_t, self.dirty, self.whole = -1e9, True, False
        self.lead = TURNS.start(hash64(key, "turn") % 100 * 0.15)                         # (s) read again this much sooner: not all of them in one step
        self.claims, self.bad = {}, {}                                                   # spot id -> (who, until);  spot id -> not before
        self.visits = {}                                                                 # who -> {"t": since, "seen": last, "g": greeted, "r": recommended to}
        self.using = {}                                                                  # who -> [what of theirs will be left, for how long, where]
        self.arr = {}
        self.marks = {}                                                                  # item entity -> "left" (by whoever was here), "set" (put down on purpose), "seen"
        self.kept_t = -1e9                                                               # when somebody of ours was last at it
        self._lie, self._ppl = (-1e9, []), (-1e9, [])
        self.role = s.get("role")
        self._box()

    def _box(self):
        e = self.e
        if e is not None:
            ys = [r["y"] for r in e.get("rooms", ())] or [e.get("y", 64)]
            lo, hi = min(ys) - 1, max(ys) + 4
            self.box = (e["x0"], lo, e["z0"], e["x1"], min(hi, lo + 30), e["z1"])
        else:
            x, y, z = self.at
            self.box = (x - OUT_R, y - 2, z - OUT_R, x + OUT_R, y + 4, z + OUT_R)
        b = self.box
        self.mid = ((b[0] + b[3] + 1) / 2.0, (b[1] + b[4] + 1) / 2.0, (b[2] + b[5] + 1) / 2.0)
        self.rad = math.dist(self.mid, (b[0], b[1], b[2])) + 1.0

    @property
    def open_air(self):
        return self.e is None

    def name(self):
        e = self.e
        if e is None:
            return "this spot"
        return e.get("name") or "the " + str(e.get("label") or e.get("store") or e.get("kind") or "place").replace("_", " ").lower()

    def to_json(self, now):
        keep = sorted(self.last.items(), key=lambda kv: -kv[1])[:120]
        return {"last": {k: round(v, 1) for k, v in keep if now - v < 2400.0}, "holes": [[list(c), h] for c, h in list(self.holes.items())[-60:]],
                "extra": [[list(c), h] for c, h in list(self.extra.items())[-60:]], "ok": [list(c) for c in list(self.ok)[-80:]], "books": self.books[-40:], "loans": self.loans,
                "at": list(self.at) if self.at else None, "role": self.role, "t": round(now, 1)}

    def empty(self):
        return not (self.holes or self.extra or self.books or self.loans or self.last)

    # ---------------------------------------------------------------- reading it
    def read(self, world, now):
        """What there is here, off the blocks: [{"id", "k", "p", "n"}]; where to stand for each is found when it is wanted."""
        x0, y0, z0, x1, y1, z1 = self.box
        y0, y1 = max(1, y0), min(H - 2, y1)
        seen, floors, whole, chunks, solid, shape, inside = [], [], True, world.chunks, B.SOLID, B.SHAPE, self.e is not None
        for x in range(x0, x1 + 1):
            cx, bx = x >> 4, (x & 15) << 4
            for z in range(z0, z1 + 1):
                c = chunks.get((cx, z >> 4))
                if c is None:
                    whole = False
                    continue
                base = (bx | (z & 15)) * H
                col = c.ids[base + y0:base + y1 + 1]
                if (x - x0) % 3 == 1 and (z - z0) % 3 == 1:           # (where the floor is, one column in nine will do)
                    roof, top = False, len(col) - 1
                    for i in range(top, -1, -1):
                        v = col[i]
                        if v:
                            roof = roof or bool(solid[v])
                        elif 0 < i < top and (roof or not inside) and not col[i + 1]:
                            v = col[i - 1]
                            if v and solid[v] and shape[v] == "cube":
                                floors.append((x, y0 + i, z))
                if SPOT_IDS.isdisjoint(col):
                    continue                                          # (nothing in this column that anybody would see to: as in most)
                for i in [i for i, v in enumerate(col) if v in SPOT_IDS][::-1]:
                    v, y = col[i], y0 + i
                    k = KIND[v]
                    if k == "door" and world.get_meta(x, y, z) & 16 or k == "bed" and world.get_meta(x, y, z) & 4:
                        continue                                      # (the upper half; the head of it)
                    seen.append((k, x, y, z, v))
        if len(seen) > MAX_SPOTS:
            r = random.Random(hash64(self.key, "spots"))
            seen = r.sample(seen, MAX_SPOTS)
        spots = [{"id": "%s:%d,%d,%d" % (k, x, y, z), "k": k, "p": (x, y, z), "n": B.BLOCKS[v]["name"], "l": B.BLOCKS[v]["label"].lower()} for k, x, y, z, v in seen]
        rooms = (self.e or {}).get("rooms") or ()
        if rooms:                                                     # (not the dark under the roof: nobody gets in there)
            floors = [c for c in floors if any(r["x0"] <= c[0] <= r["x1"] and r["z0"] <= c[2] <= r["z1"] and 0 <= c[1] - r["y"] <= 1 for r in rooms)]
        if len(floors) > 36:
            floors = random.Random(hash64(self.key, "floor")).sample(floors, 36)
        spots += [{"id": "floor:%d,%d,%d" % c, "k": "floor", "p": c, "n": "floor", "l": "floor", "s": c} for c in floors]
        if self.e is not None:
            # somebody's own room: only those who do the rooms go in there
            shut = [r for r in self.e.get("rooms", ()) if r.get("priv") in ("private", "home")]
            for s in spots:
                x, y, z = s["p"]
                if any(r["x0"] <= x <= r["x1"] and r["z0"] <= z <= r["z1"] and abs(r["y"] - y) <= 2 for r in shut):
                    s["pv"] = True
        old = {s["id"]: s for s in self.spots}
        for s in spots:
            if "s" not in s and "s" in old.get(s["id"], ()):
                s["s"] = old[s["id"]]["s"]
        self.spots, self.by = spots, {}
        for s in spots:
            self.by.setdefault(s["k"], []).append(s)
        self.read_t, self.dirty, self.whole = now, False, whole

    def fresh(self, now):
        """Read again if anything has changed, or it has been a while."""
        if self.dirty and now - self.read_t > 1.0 or now - self.read_t > RESCAN - self.lead or not self.whole and now - self.read_t > 5.0 or now < self.read_t:
            if self.dirty:
                for s in self.spots:
                    s.pop("s", None) if s["k"] != "floor" else None
            self.read(self.k.s.world, now)
        return self

    def stand(self, s):
        """Where to stand to see to something: a cell beside it (or under it, for a lamp), or None."""
        if "s" not in s:
            w, (x, y, z) = self.k.s.world, s["p"]
            f = (w.get_meta(x, y, z) or 0) & 3
            out = None
            for d in (f, (f + 2) & 3, (f + 1) & 3, (f + 3) & 3):
                dx, dz = B.DIRS[d]
                for dy in (0, -1, 1, -2, -3):
                    if dy < -1 and s["k"] not in ("lamp", "decor"):
                        continue
                    ok = nav.node_ok(w, x + dx, y + dy, z + dz)
                    if ok and ok[1] >= nav.STAND_H:
                        out = (x + dx, y + dy, z + dz)
                        break
                if out:
                    break
            if out is None and s["k"] in ("lamp", "crop", "door"):
                g = nav.nearest_standable(w, x, y - 1 if s["k"] == "lamp" else y, z, 1)
                out = tuple(g) if g and abs(g[1] - y) <= 3 else None
            s["s"] = out
        return s["s"]

    def there(self, s):
        """Is it still what it was?  (Somebody may have taken it out since.)"""
        if s["k"] == "floor":
            return True
        v = self.k.s.world.get(*s["p"])
        return v is None or bool(v) and KIND[v] == s["k"]

    def of(self, *kinds):
        return [s for k in kinds for s in self.by.get(k, ())]

    # ---------------------------------------------------------------- how it stands
    def need(self, s, now):
        """0..1: how much it wants seeing to."""
        h = HALF.get(s["k"], 600.0)
        t = self.last.get(s["id"])
        if t is None or t > now + 5.0:
            # nobody remembers when: somewhere in its round, always the same for the same thing
            t = self.last[s["id"]] = now - h * 1.7 * ((hash64(self.key, s["id"]) % 1000) / 1000.0)
        return 1.0 - 0.5 ** (max(0.0, now - t) / h)

    def did(self, s, now, k=1.0):
        t = self.last.get(s["id"], now - HALF.get(s["k"], 600.0))
        self.last[s["id"]] = t + (now - t) * k

    def wear(self, s, secs):
        """So much more has happened to it than the clock says."""
        if s["id"] in self.last:
            self.last[s["id"]] -= secs

    def state(self, now):
        """0 (a disgrace) .. 1 (spotless): how the whole of it looks to somebody walking in."""
        L = [self.need(s, now) for s in self.spots if s["k"] in ("floor", "counter", "table", "shelf", "seat")]
        v = 1.0 - (sum(L) / len(L) if L else 0.3) * 0.7
        return max(0.0, min(1.0, v - 0.05 * len(self.lying(now)) - 0.08 * len(self.holes) - 0.03 * len(self.extra)))

    def claim(self, sid, who, now, secs=30.0):
        c = self.claims.get(sid)
        if c and c[0] != who and c[1] > now:
            return False
        self.claims[sid] = (who, now + secs)
        return True

    def let_go(self, who):
        for k in [k for k, c in self.claims.items() if c[0] == who]:
            del self.claims[k]

    def free(self, sid, who, now):
        c = self.claims.get(sid)
        return (c is None or c[0] == who or c[1] <= now) and self.bad.get(sid, -1e9) <= now

    # ---------------------------------------------------------------- what lies about, and who is here
    def lying(self, now):
        """The things on its floor and its tables that are nobody's in particular: [entity]."""
        if not 0.0 <= now - self._lie[0] < 1.0:
            out = []
            for en in self.k.s.entities.near(self.mid, self.rad):
                if not boxed(en.pos, self.box) or en.dead is not None or en.item.get("k") in (HEAD, PART):
                    continue
                if en.owner and en.owner != self.k.s.player.id and (self.e is None or en.owner != self.e.get("owner")):
                    continue                                          # (somebody's: theirs to pick up)
                if en.age > 4.0 and (en.rest or en.age > 9.0):
                    out.append(en)
            self._lie = (now, out)
            if len(self.marks) > 40:
                self.marks = {i: v for i, v in self.marks.items() if i in self.k.s.entities.items}
        return [en for en in self._lie[1] if en.id in self.k.s.entities.items]

    def people(self, now):
        """Who is in here, that is a person: [(id, position, the NPC or None: the player)]."""
        if not 0.0 <= now - self._ppl[0] < 0.7:
            out = [(o.id, o.pos, o) for o in self.k.s.npcs.active.values() if o.alive and not is_android(o) and boxed(o.pos, self.box)]
            p = self.k.s.player
            if p.body.alive and boxed(p.pos, self.box) and not getattr(p, "flying", False):
                out.append((p.id, p.pos, None))
            self._ppl = (now, out)
        return self._ppl[1]

    def store_at(self, near=None):
        """A container in it, the nearest first."""
        L = [s for s in self.by.get("store", ()) if B.CONTAINER[self.k.s.world.get(*s["p"]) or 0]]
        return sorted(L, key=lambda s: math.dist(s["p"], near)) if near is not None else L

    # ---------------------------------------------------------------- what is done to it
    def broken(self, c, bid, meta, tile, who, now):
        """A block of it is gone.  True: that is a loss to it (not just what somebody had put there)."""
        self.dirty = True
        if self.extra.pop(c, None) is not None or c in self.ok:
            self.ok.discard(c)
            return False
        tags = B.BLOCKS[bid]["tags"]
        if "natural" in tags or B.SHAPE[bid] in ("crop", "layer") or self.e is None and KIND[bid] is None:
            return False
        self.holes[c] = [int(bid), int(meta), round(now, 1), who, {k: tile[k] for k in TILE_KEEP if tile and k in tile} or None]
        while len(self.holes) > 80:
            self.holes.pop(next(iter(self.holes)))
        return True

    def put(self, c, bid, who, now):
        """A block that was never here.  "mended": it fills a hole;  "nice": one would like it there;  "odd": what is that doing here?"""
        self.dirty = True
        h = self.holes.pop(c, None)
        if h is not None and (h[0] == bid or B.SHAPE[h[0]] == B.SHAPE[bid]):
            return "mended"
        if h is not None:
            self.extra[c] = [int(bid), round(now, 1), who]
            return "odd"
        tags = B.BLOCKS[bid]["tags"]
        if KIND[bid] is not None or any(t in tags for t in NICE):
            self.ok.add(c)
            return "nice"
        self.extra[c] = [int(bid), round(now, 1), who]
        return "odd"

    # ---------------------------------------------------------------- time going by in it
    def pass_time(self, now, dt, light):
        """Feet, elbows and crumbs; and what people leave behind them."""
        ppl = self.people(now)
        for pid, pos, o in ppl:
            v = self.visits.get(pid)
            if v is None or now - v["seen"] > 25.0:
                self.visits[pid] = v = {"t": now, "seen": now, "g": None, "r": None}
            v["seen"] = now
            best = None
            for k in ("floor", "seat", "table", "counter"):
                for s in self.by.get(k, ()):
                    d = abs(s["p"][0] + 0.5 - pos[0]) + abs(s["p"][2] + 0.5 - pos[2]) + abs(s["p"][1] - pos[1])
                    if d < 2.4 and (best is None or d < best[0]):
                        best = (d, s)
            if best:
                self.wear(best[1], dt * TRAFFIC.get(best[1]["k"], 2.0))
            if o is not None:
                self.people_leave(o, now, dt)
        for pid in [p for p, u in self.using.items() if p not in {q[0] for q in ppl}]:
            u = self.using.pop(pid)
            if u[1] > 14.0:
                self.leave(u[0], now, near=u[2])
        for pid in [p for p, v in self.visits.items() if now - v["seen"] > 90.0]:
            del self.visits[pid]
        if self.role and self.whole and self.spots:
            opened = light > 0.25 or self.role in ("tavern", "hotel", "clinic", "stage", "kitchen")
            for what, at, every, cap in ARRIVES.get(self.role, ()):
                t = self.arr.get(what)
                if t is None:
                    self.arr[what] = now + every * random.uniform(0.15, 1.0)
                elif now >= t:
                    self.arr[what] = now + every * random.uniform(0.6, 1.5) * (1.0 if opened else 3.0)
                    if sum(1 for en in self.lying(now) if en.item["k"] == what) < cap:
                        self.leave(what, now, kinds=at)

    def people_leave(self, o, now, dt):
        """What this one is using that will be lying there when they have gone."""
        h, a = str(o.held or ""), o.anim
        what = "glass_goblet" if h in ("ale", "wine", "coffee", "tea", "beer", "juice", "cider") or a in ("sip", "drink") else "plate" if a == "eat" else \
            "book" if h == "book" or a == "read" or a == "sit" and self.role in ("library", "school") else "paper" if a in ("write", "type") and self.role in ("clerk", "school") else None
        u = self.using.get(o.id)
        if u is None:
            if what:
                self.using[o.id] = [what, 0.0, [round(v, 2) for v in o.pos]]
            return
        if what == u[0] and math.dist(u[2], o.pos) < 2.0:
            u[1] += dt
        elif math.dist(u[2], o.pos) > 2.6 or what and what != u[0] and u[1] < 6.0:
            del self.using[o.id]
            if u[1] > 14.0 and random.random() < 0.85 - o.tags.get("neat", 0) * 0.7:
                self.leave(u[0], now, near=u[2])

    def leave(self, what, now, near=None, kinds=("table", "desk", "counter", "seat")):
        """One of those, left lying: on whatever is there to put it on.  The entity, or None."""
        L = [s for s in self.of(*kinds) if near is None or math.dist((s["p"][0] + 0.5, s["p"][1], s["p"][2] + 0.5), near) < 3.0]
        if not L and near is None:
            return None
        w = self.k.s.world
        if L:
            s = min(L, key=lambda s: math.dist(s["p"], near)) if near is not None else random.choice(L)
            x, y, z = s["p"]
            if w.get(x, y + 1, z) and s["k"] != "floor" and B.SOLID[w.get(x, y + 1, z)]:
                return None
            pos = (x + 0.5 + random.uniform(-0.2, 0.2), y + (0.1 if s["k"] == "floor" else 1.06), z + 0.5 + random.uniform(-0.2, 0.2))
        else:
            pos = (near[0], near[1] + 0.3, near[2])
        it = self.shelf_book() if what == "book" else I.make(what, 1)
        if it is None:
            return None
        en = self.k.s.entities.drop(it, pos, vel=(0.0, 0.0, 0.0), owner=None, delay=0.4)
        self.marks[en.id] = "left"
        return en

    def shelf_book(self, rng=random):
        """One off its shelves: somebody's that was handed in here, or one of its own."""
        if self.books and rng.random() < 0.4:
            return self.books.pop(rng.randrange(len(self.books)))
        t = self.k.s.townreg.town_at(self.mid[0], self.mid[2])
        it = make_book(rng, (t or {}).get("culture", "hearth"))
        it["lib"] = self.key
        return it


class Places:
    """All of them that anybody has to do with (AndroidManager.places), saved in androids.json."""

    def __init__(self, m):
        self.m, self.s = m, m.s
        self.all = {}
        self.saved = {}
        self.t = 0.0
        self.acc = TURNS.start(0.5)

    def to_json(self):
        now = self.s.clock.t
        out = dict(self.saved)
        for k, p in self.all.items():
            if not p.empty():
                out[k] = p.to_json(now)
        if len(out) > 60:
            out = dict(sorted(out.items(), key=lambda kv: -float(kv[1].get("t") or 0.0))[:60])
        return out

    def load(self, d):
        self.all, self.saved = {}, dict(d or {})

    def get(self, e):
        """The place a building is."""
        k = e["key"]
        p = self.all.get(k)
        if p is None or p.e is not e:
            p = self.all[k] = Place(self, k, e, saved=self.saved.pop(k, None) or (p.to_json(self.s.clock.t) if p else None))
        return p

    def spot(self, pos):
        """The place a spot in the open is."""
        c = (int(math.floor(pos[0])), int(math.floor(pos[1] + 0.05)), int(math.floor(pos[2])))
        for p in self.all.values():
            if p.at is not None and math.dist(p.at, c) < 3.0:
                return p
        k = "at:%d,%d,%d" % c
        p = self.all[k] = Place(self, k, None, at=c, saved=self.saved.pop(k, None))
        return p

    def of(self, n):
        """Where this one belongs: its post, or its job; None if nowhere."""
        ad = n.ad
        post, job = ad.get("post"), n.d.get("job") or {}
        e = self.s.townreg.by_key.get(job.get("key")) if job.get("key") else None
        if e is None and post:
            e = self.s.townreg.building_at(post[0], post[2])
            if e is not None and e.get("kind") in ("plaza", "field", "graveyard", "garden", "camp"):
                e = None
        if e is not None and (post is None or e["x0"] - 3 <= post[0] <= e["x1"] + 4 and e["z0"] - 3 <= post[2] <= e["z1"] + 4):
            return self.get(e)
        return self.spot(post) if post else None

    def here(self, n):
        """Where it happens to be."""
        e = self.s.townreg.building_at(n.pos[0], n.pos[2])
        return self.get(e) if e is not None and e.get("status") == "built" and e.get("kind") not in ("plaza", "field", "graveyard", "garden", "camp") else None

    def around(self, pos, m=0.0):
        return [p for p in self.all.values() if boxed(pos, p.box, m)]

    def step(self, dt, now):
        """The places somebody of ours is keeping, going on as places do."""
        self.acc += dt
        if self.acc < 1.0:
            return
        dt, self.acc = self.acc, 0.0
        light = self.s.clock.daylight()
        for k, p in list(self.all.items()):
            if now - p.kept_t > 40.0:
                if now - p.kept_t > 900.0 and p.kept_t > 0 and len(self.all) > 24:
                    self.saved[k] = p.to_json(now)
                    del self.all[k]
                continue
            p.fresh(now).pass_time(now, dt, light)

    # ---- the world's own edits
    def on_broken(self, c, bid, meta, tile, who, now):
        """[(place, was it a loss)] of the places it was part of."""
        return [(p, p.broken(c, bid, meta, tile, who, now)) for p in self.around(c) if now - p.kept_t < 400.0]

    def on_put(self, c, bid, who, now):
        return [(p, p.put(c, bid, who, now)) for p in self.around(c) if now - p.kept_t < 400.0]


__all__ = ["Place", "Places", "KIND", "HALF", "WORDS", "GOES", "LITTER", "ARRIVES", "make_book", "boxed", "DUE", "HOUR"]

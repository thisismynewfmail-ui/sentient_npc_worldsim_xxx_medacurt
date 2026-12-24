"""Who is where when a town gets its androids, and how worn.

Once for every town that has any ("androids": the town's level, set when the world was made - world/options.py android_level), as
soon as its buildings are known: at world creation, or when a town of the largest worlds first wakes (manager._people_towns).

  behind the counters   libraries, clinics, museums, schools, halls: nandroids where there is money, day and night; plain units and
                        fembots in shops, bars and offices; labor robots at gates, forges, sites and docks
  in the homes          a maid or two, where the houses are large enough to need one and the people rich enough to say so
  in the streets        sweepers, some with somebody's head on them; strays nobody came back for; a head in a gutter
  on their rounds       the small machines on tracks: mowers, ploughs, couriers, barrows, carts, beat units (rounds.py)
  in the machines       the terminals, servers, plinths, songboxes and racks its rooms were built with, and what the works
                        department put up outside: lamps, signs, gate posts, a frame of straps on a wall by a bar
  at the works          units in the factory's pods and heads waiting on its rack; the recycler's racks, with a day on each tag
  out in the country    a few that walked, or were driven out and left (`wild`)

How worn each one is follows from the place (maker.age): what it earns, whether there is a factory to be mended at, what the work
was, how long ago it was made - so a rich city's are near enough new and a poor one's are half somebody else.
"""
import math
import random

from ..core import errors
from ..core.rng import hash64, clamp
from ..world import blocks as B
from . import catalog as K
from . import machines as MC
from . import maker as MK
from . import parts as P
from . import rounds as RD
from .plant.manager import ARCH as PL_ARCH

DAY = 1200.0
SIZE = {"hamlet": 0, "camp": 0, "village": 1, "farm": 1, "fishing": 1, "mining": 1, "monastery": 0, "fortress": 2, "ruins": 0, "town": 2, "industrial": 3,
        "city": 3, "metropolis": 4}
STAFF = [(0, 1), (1, 3), (4, 7), (9, 14), (16, 24)]              # whole ones with work to do, by the size of the town
# what the androids of a kind of place do there, and what kinds they are (weights where it is rich, where it is poor)
WORK = {
    "library": ("library", {"nandroid": 7, "basic": 3, "fembot": 1}, {"nandroid": 3, "basic": 5, "fembot": 2}, 3.0),
    "museum": ("museum", {"nandroid": 4, "basic": 4, "fembot": 1, "labor": 1}, {"basic": 6, "nandroid": 1}, 2.4),
    "clinic": ("clinic", {"nandroid": 6, "basic": 2, "fembot": 2}, {"basic": 4, "nandroid": 2, "fembot": 2}, 2.6),
    "school": ("school", {"nandroid": 6, "basic": 3}, {"basic": 5, "nandroid": 2}, 1.8),
    "town_hall": ("clerk", {"nandroid": 2, "basic": 7, "fembot": 3}, {"basic": 7, "fembot": 2}, 2.0),
    "bank": ("clerk", {"fembot": 5, "basic": 5, "nandroid": 1}, {"basic": 6, "fembot": 2}, 1.4),
    "exchange": ("clerk", {"fembot": 4, "basic": 5}, {"basic": 6, "fembot": 2}, 1.2),
    "convenience_store": ("shop", {"basic": 6, "fembot": 4, "nandroid": 1}, {"basic": 6, "fembot": 4}, 1.8),
    "general_store": ("shop", {"basic": 6, "fembot": 4, "nandroid": 1}, {"basic": 6, "fembot": 4}, 1.3),
    "boutique": ("shop", {"fembot": 7, "nandroid": 2, "basic": 1}, {"fembot": 4, "basic": 3}, 1.2),
    "clothier": ("shop", {"fembot": 5, "nandroid": 2, "basic": 3}, {"fembot": 3, "basic": 4}, 1.0),
    "coffee_shop": ("tavern", {"nandroid": 3, "fembot": 4, "basic": 4}, {"basic": 5, "fembot": 4}, 1.5),
    "tavern": ("tavern", {"fembot": 6, "nandroid": 1, "basic": 4}, {"fembot": 6, "basic": 3, "labor": 1}, 1.7),
    "eatery": ("kitchen", {"basic": 6, "nandroid": 1, "fembot": 3}, {"fembot": 4, "basic": 5}, 1.2),
    "bakery": ("kitchen", {"nandroid": 2, "basic": 5, "fembot": 2}, {"basic": 5, "fembot": 3}, 0.8),
    "music_hall": ("stage", {"fembot": 6, "nandroid": 3, "basic": 1}, {"fembot": 6, "basic": 2}, 1.2),
    "guardhouse": ("guard", {"labor": 6, "fembot": 2, "basic": 3}, {"labor": 5, "basic": 4, "fembot": 1}, 1.7),
    "machine_shop": ("laborer", {"labor": 5, "basic": 4}, {"fembot": 4, "labor": 3, "basic": 4}, 1.6),
    "smithy": ("forge", {"labor": 6, "basic": 3}, {"labor": 4, "fembot": 3, "basic": 3}, 1.2),
    "builders_guild": ("builder", {"labor": 8, "basic": 2}, {"labor": 5, "fembot": 3, "basic": 3}, 1.8),
    "masonry": ("builder", {"labor": 7, "basic": 2}, {"labor": 4, "fembot": 3, "basic": 3}, 1.0),
    "fish_market": ("dock", {"labor": 5, "basic": 4}, {"fembot": 4, "basic": 4, "labor": 3}, 1.0),
    "seed_store": ("farm", {"basic": 4, "labor": 4}, {"fembot": 4, "basic": 4, "labor": 2}, 0.8),
    "stables": ("farm", {"labor": 4, "basic": 4}, {"fembot": 3, "basic": 4}, 0.6),
    "android_factory": ("porter", {"labor": 4, "basic": 5, "fembot": 1}, {"basic": 5, "fembot": 3, "labor": 2}, 3.0),
    "android_recycler": ("porter", {"labor": 3, "basic": 5}, {"fembot": 5, "basic": 4, "nandroid": 1}, 3.0),
}
KIND_WORK = {"warehouse": ("porter", {"labor": 6, "basic": 4}, {"fembot": 5, "basic": 4, "labor": 3}, 1.8),
             "factory": ("laborer", {"labor": 6, "basic": 4}, {"fembot": 6, "basic": 4, "labor": 3}, 2.2),
             "hospital": ("clinic", {"nandroid": 7, "basic": 2, "fembot": 1}, {"nandroid": 3, "basic": 5}, 3.0),
             "office": ("clerk", {"basic": 5, "fembot": 4, "nandroid": 2}, {"basic": 6, "fembot": 3}, 1.4)}
ARCH_WORK = {"hotel": ("hotel", {"nandroid": 5, "basic": 4, "fembot": 3}, {"fembot": 5, "basic": 5}, 2.6), "rail_station": ("porter", {"basic": 6, "labor": 2, "nandroid": 1},
                                                                                                                  {"basic": 6, "fembot": 3}, 2.0),
             "android_house": ("laborer", {"basic": 9, "labor": 4}, {"basic": 9, "labor": 4}, 2.4),       # (somebody sweeps)
             "prison": ("guard", {"labor": 8, "basic": 2}, {"labor": 7, "basic": 2}, 2.0), "fire_station": ("guard", {"labor": 7, "basic": 2}, {"labor": 5, "basic": 3}, 1.6)}
# whose heads end in the machines: anybody's, but the commonest are the commonest
HEADS = {"basic": 11, "fembot": 8, "nandroid": 4, "labor": 3}


def _wpick(rng, w):
    items = list(w.items())
    x = rng.random() * sum(v for _, v in items)
    for k, v in items:
        x -= v
        if x <= 0:
            return k
    return items[-1][0]


class Town:
    def __init__(self, m, t):
        self.m, self.t = m, t
        self.s = m.s
        self.mgr = m.s.npcs
        self.rng = random.Random(hash64(m.s.seed, "town androids", t["id"]))
        self.wealth = float(t.get("wealth", 0.4) or 0.0)
        self.lvl = float(t.get("androids") or 0.0)
        self.size = SIZE.get(t.get("type"), 1)
        self.es = [e for e in m.s.townreg.buildings.get(t["id"], ()) if e.get("status") == "built"]
        self.factory = any(e.get("store") == "android_factory" for e in self.es)
        self.year = m.year()
        self.n = 0
        self.taken = {}                  # building key -> stands used

    # ---- making one
    def unit(self, cls, role, own, form="whole", wear=1.0, mdl=None, q=5):
        rng = self.rng
        d = MK.unit(rng, self.mgr.new_id(), self.t, self.s.hist, cls, mdl, role=role, own=own, year=self.year, q=q)
        if role != "sale":
            MK.age(rng, d, (self.year - d["android"]["made"]) * wear, self.wealth, self.factory, role, year=self.year)
        if form == "head":
            MK.strip(rng, d, "head")
        d["backstory"] = MK.story(rng, d, self.t, self.s.hist, role)
        MK.give_things(rng, d, role)
        return d

    def put(self, d, pos, yaw=0.0):
        self.m.register(d, pos, yaw)
        self.n += 1
        return d

    # ---- places
    def stands(self, e):
        """Places to stand in a building where an android could work: behind its counters, at its desks, by its docks and shelves."""
        used = self.taken.setdefault(e["key"], set())
        pri = {"counter": 0, "station": 1, "desk": 1, "reception": 0, "amount": 2, "workbench": 2, "bookshelf": 2, "storage": 3, "terminal": 3, "stove": 3, "table": 4,
               "decor": 5, "seat": 6}
        out = []
        for a in e.get("anchors", ()):
            st = a.get("s")
            if not st or a["k"] not in pri or tuple(st) in used:
                continue
            if a["k"] == "station" and a.get("owner"):
                continue                                     # (somebody's bench: not theirs)
            if self.privacy(e, st) in ("private", "home") and a["k"] not in ("station", "counter"):
                continue
            out.append((pri[a["k"]] + self.rng.random() * 1.4, a))
        out.sort(key=lambda x: x[0])
        return [a for _, a in out]

    def privacy(self, e, st):
        for r in e.get("rooms", ()):
            if r["x0"] <= st[0] <= r["x1"] and r["z0"] <= st[2] <= r["z1"] and abs(r["y"] - st[1]) <= 1:
                return r.get("priv") or "public"
        return "public"

    @staticmethod
    def face_from(a):
        """Standing at an anchor: turned to what it is a stand for - or, behind a counter, to whoever comes to it."""
        s, p = a["s"], a["p"]
        if a["k"] in ("counter", "reception") and a.get("c"):
            p = a["c"]
        return math.atan2(-(p[0] - s[0]), -(p[2] - s[2]))

    # ---- the parts of it
    def staff(self):
        rng = self.rng
        lo, hi = STAFF[min(4, self.size)]
        want = int(round(rng.uniform(lo, hi) * self.lvl * (0.85 + 0.3 * self.wealth)))
        pool = []
        for e in self.es:
            w = ARCH_WORK.get(e.get("arch")) or WORK.get(e.get("store")) or KIND_WORK.get(e.get("kind"))
            if w:
                pool += [(w, e)] * (2 if w[0] in ("porter", "laborer", "clinic", "library") and self.size >= 3 else 1)
        rng.shuffle(pool)
        # the places that want one most first (a library before a cobbler's), then the rest as they come
        pool.sort(key=lambda we: -we[0][3] * (0.5 + rng.random()))
        done = 0
        for (role, rich, poor, _), e in pool:
            if done >= want:
                break
            sts = self.stands(e)
            if not sts:
                continue
            mix = {c: v * (1.4 if c == "basic" else 1.0) for c, v in (rich if rng.random() < self.wealth * 1.15 else poor).items()}
            cls = _wpick(rng, mix)
            a = sts[0]
            self.taken[e["key"]].add(tuple(a["s"]))
            own = e.get("owner") or "town:%s" % self.t["id"]
            d = self.unit(cls, role, own)
            d["job"] = {"key": e["key"], "store": e.get("store")}
            yaw = self.face_from(a)
            pos = [a["s"][0] + 0.5, a["s"][1] + 0.02, a["s"][2] + 0.5]
            d["android"]["post"] = [round(v, 2) for v in pos] + [round(yaw, 2)]
            d["loc"] = {"kind": "work", "key": e["key"]}
            if role in ("porter", "laborer", "builder", "dock", "farm") and len(sts) > 2:
                b = max(sts[1:], key=lambda q: math.dist(q["s"], a["s"]) + rng.random() * 3)
                if math.dist(b["s"], a["s"]) > 3.0:
                    d["android"]["haul"] = [list(a["s"]), list(b["s"])]
            self.put(d, pos, yaw)
            done += 1

    def maids(self):
        """Where the houses have rooms enough and the people money enough."""
        rng = self.rng
        homes = [e for e in self.es if e.get("kind") in ("manor", "palace", "house") and e.get("tier", 1) >= 3 and e.get("residents")]
        rng.shuffle(homes)
        k = int(round(len(homes) * 0.1 * self.lvl * self.wealth + rng.random() * 0.6))
        for e in homes[:min(k, 1 + self.size)]:
            sts = [a for a in e.get("anchors", ()) if a.get("s") and a["k"] in ("stove", "sink", "table", "bookshelf", "storage", "decor")]
            if not sts:
                continue
            a = rng.choice(sts)
            own = e.get("owner") or e["residents"][0]
            d = self.unit(_wpick(rng, {"nandroid": 5, "basic": 4, "fembot": 3}), "maid", own)
            d["job"] = {"key": e["key"], "store": None}
            pos = [a["s"][0] + 0.5, a["s"][1] + 0.02, a["s"][2] + 0.5]
            d["android"]["post"] = [round(v, 2) for v in pos] + [round(self.face_from(a), 2)]
            d["loc"] = {"kind": "work", "key": e["key"]}
            self.put(d, pos)

    def street_spot(self, e=None, off=2.0):
        """A spot on the street by somebody's door: (x, y, z, the way the building faces)."""
        rng = self.rng
        for _ in range(12):
            q = e or rng.choice(self.es)
            o, d = q.get("outside"), q.get("door")
            if not o or not d or q.get("kind") in ("plaza", "field", "graveyard", "garden"):
                if e is not None:
                    return None
                continue
            dx, dz = o[0] - d[0], o[2] - d[2]
            s = 1 if rng.random() < 0.5 else -1
            f = 0 if dz < 0 else 2 if dz > 0 else 1 if dx > 0 else 3
            lat = off * s
            return (o[0] + (lat if dx == 0 else 0), o[1], o[2] + (lat if dz == 0 else 0), f)
        return None

    # what kind of place has which of the yard machines (errand.py): (weight, what it takes: (tag of the place, how much of it))
    ERRANDS = {"gibbet": (3.0, "old"), "glazier": (3.0, "new"), "scour": (3.0, None), "feeder": (3.0, "cold"), "courier": (4.0, None), "maw": (3.5, "poor"), "vigil": (2.2, "new"),
               "lung": (2.0, "big"), "bearer": (2.0, "old"), "scaffold": (2.4, None), "gullet": (2.6, "poor"), "reaper": (2.6, "green"), "knacker": (2.6, "poor"), "pall": (2.0, "wet"),
               "larder": (2.0, "rich"), "wheel": (2.4, "green"), "clinker": (2.4, "old"), "choir": (1.8, "rich"), "paviour": (2.6, "poor"), "courser": (2.2, None)}

    def errands(self):
        """The yard machines, each on its beat: what sort of town it is says which.  Where money is short, more of them steered by somebody
        who used to have a body of their own."""
        rng, t = self.rng, self.t
        if self.size < 1 or not self.es or self.lvl <= 0.0:
            return
        tech, temp = float(t.get("tech", 0.5) or 0.5), float(t.get("temp", 14) or 14)
        is_ = {"old": tech < 0.72, "new": tech > 0.62, "poor": self.wealth < 0.5, "rich": self.wealth > 0.45, "big": self.size >= 3, "green": any(e.get("kind") in ("field", "garden", "farmhouse") for e in self.es),
               "cold": temp < 12, "wet": str(t.get("biome", "")).startswith(("forest", "swamp", "rain", "temperate", "coast"))}
        k = [0.5, 1.2, 2.2, 3.8, 5.6][min(4, self.size)] * (0.5 + 0.7 * self.lvl) + rng.random()
        w = {key: v * (1.0 if tag is None else 1.8 if is_[tag] else 0.45) for key, (v, tag) in self.ERRANDS.items()}
        for _ in range(int(k)):
            if not w:
                break
            key = _wpick(rng, w)
            del w[key]                                            # (one of a kind: people here know it by name)
            sp = self.street_spot()
            if not sp:
                continue
            pos = [sp[0] + 0.5, sp[1] + 0.02, sp[2] + 0.5]
            d = self.unit("errand", "errand", "town:%s" % t["id"], mdl=K.INDEX["errand"][key])
            if rng.random() < 0.34 + 0.4 * (1.0 - self.wealth):
                cls = _wpick(rng, {"nandroid": 4, "fembot": 5, "basic": 5, "labor": 1.4})
                h = self.unit(cls, "errand", "town:%s" % t["id"], wear=1.1)
                when = self.year - rng.randint(0, 7)
                nm = K.MODELS["errand"][K.INDEX["errand"][key]]["name"].lower()
                h["android"]["parts"]["torso"] = d["android"]["parts"]["torso"]
                h["outfit"] = {q: v for q, v in h["outfit"].items() if q in ("hat", "face")}
                h["android"]["hist"].append([-rng.uniform(0.2, 6.0) * MK.YEAR, "the body was wanted elsewhere, in %d; head put on %s %s that had lost its own" % (when, "an" if nm[0] in "aeiou" else "a", nm)])
                h["backstory"] = MK.story(rng, h, t, self.s.hist, "errand")
                d = h
            d["android"]["role"] = "errand"
            self.put(d, pos)

    def rounds(self):
        """The ones on tracks: sweepers in every part of a paved town, and whatever else the place has a use for (rounds.py)."""
        RD.town(self)

    def sweeper(self, beat):
        rng = self.rng
        for sp in beat[:1]:
            d = self.unit("tracked", "sweep", "town:%s" % self.t["id"], mdl=K.INDEX["tracked"][rng.choice(("sweeper", "sweeper", "sweeper", "sweeper", "washer"))])
            if rng.random() < 0.8:
                # the head was somebody's: a maid whose body gave out, a hostess, a clerk
                cls = _wpick(rng, {"nandroid": 5, "fembot": 5, "basic": 5, "labor": 1})
                h = self.unit(cls, "sweep", "town:%s" % self.t["id"], wear=1.1)
                t = d["android"]["parts"]["torso"]
                when = self.year - rng.randint(0, 7)
                h["android"]["parts"]["torso"] = t
                h["outfit"] = {k: v for k, v in h["outfit"].items() if k in ("hat", "face")}
                h["android"]["hist"].append([-rng.uniform(0.2, 6.0) * MK.YEAR, "body gave out in %d; head bolted to a street sweeper" % when])
                h["backstory"] = MK.story(rng, h, self.t, self.s.hist, "sweep")
                d = h
            d["android"]["role"] = "sweep"
            RD._give(d, "sweep", beat, rng)
            self.put(d, [sp[0] + 0.5, sp[1] + 0.02, sp[2] + 0.5])

    def machine_head(self, kind, pos, f, own=None, wear=1.15, cls=None, days=None, role=None):
        """Somebody's head, in a machine."""
        rng = self.rng
        cls = cls or _wpick(rng, HEADS)
        d = self.unit(cls, role or rng.choice(("shop", "laborer", "maid", "clerk", "stage", "porter") if cls != "labor" else ("builder", "dock", "guard")), own or "town:%s" % self.t["id"],
                      form="head", wear=wear)
        days = rng.uniform(5.0, 420.0) if days is None else days
        ad = d["android"]
        ad["at"] = {"m": kind, "p": list(pos) if pos else None, "f": f, "t": round(-days * DAY, 1), "by": None}
        ad["against"] = rng.random() < 0.85
        ad["wired"], ad["work_heat"] = bool(MC.KINDS[kind]["wired"]), MC.KINDS[kind]["heat"]
        ad["hist"].append([-days * DAY, "body sold off; head fastened into %s" % MC.art(kind)])
        dv = MC.DEVICES.get(kind) or {}
        if dv.get("eats"):                                     # (what is left of somebody, after so many days of that: dark.py)
            ad["left"] = round(max(0.06, min(1.0, 1.0 - dv["eats"] * days * 0.034 * (0.45 + 0.55 * min(1.0, K.CLASS[cls]["feel"])) * rng.uniform(0.5, 1.4))), 3)
        d.setdefault("body", {})["charge"] = 1.0 if ad["wired"] else round(rng.uniform(0.3, 0.9), 2)
        d["backstory"] += " Now all there is of %s is a head, and the head is part of %s." % (d["first"], MC.art(kind))
        d["job"] = None
        return d

    def whose(self, kind):
        """What sort of head one of the newer machines has got hold of.  (A nandroid's is worth more as a nandroid: there are fewer.)"""
        c = (MC.DEVICES.get(kind) or {}).get("cls")
        return _wpick(self.rng, {k: w * {"nandroid": 0.48, "basic": 1.15}.get(k, 1.0) for k, w in c.items()}) if c else None

    def machines(self):
        """The cradles the rooms were built with: somebody in most of them."""
        rng = self.rng
        for e in self.es:
            for a in e.get("anchors", ()):
                k = a.get("mk")
                if a["k"] != "amount" or k not in MC.KINDS or k == "android_rack":
                    continue
                c, f = tuple(int(v) for v in a["p"]), int(a.get("f", 2)) & 3
                own = e.get("owner") or "town:%s" % self.t["id"]
                if rng.random() < 0.82:
                    # (a plinth holds what is worth looking at: a nandroid, a Unit Zero; a songbox somebody who can sing)
                    cls = _wpick(rng, {"nandroid": 4, "basic": 5, "fembot": 2, "labor": 2}) if k == "head_plinth" else \
                        _wpick(rng, {"nandroid": 3, "fembot": 6, "basic": 3}) if k == "head_jukebox" else self.whose(k)
                    d = self.machine_head(k, c, f, own, cls=cls)
                    self.put(d, MC.neck(k, c, f), MC.yaw_of(f))
                    self.m.fix[c] = {"k": k, "f": f, "aid": d["id"], "own": own}
                else:
                    self.m.fix[c] = {"k": k, "f": f, "aid": None, "own": own}

    def street_machines(self):
        """What the works department did with the rest: put up out of doors by the manager when the ground is there to stand it on."""
        rng = self.rng
        if self.size < 1 or not self.es:
            return
        k = int(round((0.5 + 2.0 * self.size) * self.lvl * (1.5 - self.wealth * 0.8) * rng.uniform(0.6, 1.2)))
        cold = 1.35 - self.wealth
        for _ in range(k):
            kind = _wpick(rng, dict({"head_lamp": 5.0, "head_sign": 2.2, "head_turnstile": 1.4, "head_vendor": 1.4, "head_harness": 1.1 * cold}, **{q: d["street"] * (cold if q == "head_striker" or d.get("dark") else 1.0) for q, d in MC.DEVICES.items() if d["street"]}))
            es = None
            if kind == "head_sign":
                es = [e for e in self.es if e.get("store")]
            elif kind == "head_turnstile":
                es = [e for e in self.es if e.get("kind") in ("townhall", "guardhouse", "museum", "exchange", "factory", "bank") or e.get("arch") in ("rail_station", "prison")]
            elif kind == "head_siren":
                es = [e for e in self.es if e.get("kind") in ("townhall", "guardhouse") or e.get("arch") in ("rail_station", "prison", "fire_station")]
            elif kind == "head_knell":
                es = [e for e in self.es if e.get("kind") == "temple"] or [e for e in self.es if e.get("kind") == "townhall"]
            elif kind == "head_loyal":
                es = [e for e in self.es if e.get("kind") in ("townhall", "guardhouse", "factory") or e.get("arch") == "rail_station"]
            elif kind == "head_scraper":
                es = [e for e in self.es if e.get("kind") in ("townhall", "tavern", "bank", "shop", "manor", "temple")]
            elif kind in ("head_numbers", "head_herald"):
                es = [e for e in self.es if e.get("arch") in ("ashen_radio_shack", "ashen_bunker", "power_station", "warehouse", "ashen_salvage_yard") or e.get("kind") in ("factory", "warehouse", "workshop", "shack")]
            elif kind in ("head_striker", "head_teller", "head_merry", "head_dreadful"):
                es = [e for e in self.es if e.get("store") in ("tavern", "arcade", "coffee_shop", "eatery", "music_hall")]
            elif kind == "head_harness":
                es = [e for e in self.es if e.get("store") in ("tavern", "pawnshop", "gunsmith", "android_recycler", "machine_shop")]
            e = rng.choice(es) if es else rng.choice(self.es)
            sp = self.street_spot(e, off=rng.choice((2, 3)) if kind != "head_lamp" else rng.choice((3, 4)))
            if not sp:
                continue
            own = (e.get("owner") if kind in ("head_sign", "head_vendor", "head_harness") else None) or "town:%s" % self.t["id"]
            posts = 2 if kind in ("head_lamp", "head_vane") else 1 if kind in ("head_harness", "head_siren") else 0
            if kind == "head_harness":
                kind = "head_lamp" if rng.random() < 0.3 else "head_scarecrow" if self.wealth < 0.2 and rng.random() < 0.3 else "head_turnstile"
                posts = 2 if kind == "head_lamp" else 0
            d = self.machine_head(kind, None, sp[3], own, cls=self.whose(kind))
            pos = [sp[0] + 0.5, sp[1] + posts + MC.KINDS[kind]["at"][1], sp[2] + 0.5]
            self.put(d, pos, MC.yaw_of(sp[3]))
            self.m._plant({"x": int(sp[0]), "z": int(sp[2]), "lvl": int(sp[1]), "k": kind, "f": sp[3], "aid": d["id"], "own": own, "posts": posts})
        fields = [e for e in self.es if e.get("kind") == "field"]
        rng.shuffle(fields)
        for e in fields[:1 + (rng.random() < 0.3)]:
            if rng.random() > 0.3 + 0.4 * self.lvl:
                continue
            x, z = (e["x0"] + e["x1"]) // 2, (e["z0"] + e["z1"]) // 2
            f = rng.randrange(4)
            d = self.machine_head("head_scarecrow", None, f, "town:%s" % self.t["id"], role="farm")
            self.put(d, [x + 0.5, e["y"] + 2.0, z + 0.5], MC.yaw_of(f))
            self.m._plant({"x": x, "z": z, "k": "head_scarecrow", "f": f, "aid": d["id"], "own": "town:%s" % self.t["id"], "posts": 0})

    def strays(self):
        rng = self.rng
        if not self.es:
            return
        k = int(round(self.size * self.lvl * (1.25 - self.wealth) * rng.uniform(0.3, 0.9)))
        for _ in range(k):
            sp = self.street_spot(off=rng.choice((2, 3, 4)))
            if not sp:
                continue
            cls = _wpick(rng, {"basic": 5, "fembot": 5, "nandroid": 2, "labor": 2})
            d = self.unit(cls, "stray", None, wear=1.25)
            d["android"]["gov"] = round(d["android"]["gov"] * rng.uniform(0.2, 0.8), 3)
            self.put(d, [sp[0] + 0.5, sp[1] + 0.02, sp[2] + 0.5], rng.uniform(-3, 3))
        heads = int(self.size * self.lvl * (1.15 - self.wealth) * rng.uniform(0.0, 1.1) + 0.3)
        for _ in range(heads):
            sp = self.street_spot(off=rng.choice((3, 4)))
            if not sp:
                continue
            d = self.unit(_wpick(rng, HEADS), "stray", None, form="head", wear=1.2)
            days = rng.uniform(0.5, 40.0)
            d["android"]["hist"].append([-days * DAY, rng.choice(("left in the street when the cart was full", "thrown out of a moving van", "put out with the bins",
                                                                "dropped, and nobody came back"))])
            d.setdefault("body", {})["charge"] = round(clamp(0.95 - days * 0.02, 0.06, 1.0), 2)
            d["android"]["rest"] = rng.choice(([0.0, 0.0], [0.0, 1.5], [0.0, -1.5], [-1.35, 0.1]))
            self.put(d, [sp[0] + 0.5, sp[1] + 0.03, sp[2] + 0.5], rng.uniform(-3, 3))

    def the_works(self):
        rng = self.rng
        for e in self.es:
            if e.get("store") == "android_factory":
                own = "shop:%s" % e["key"]
                mix = [("nandroid", 3), ("fembot", 4), ("basic", 3), ("labor", 2)]
                pods = [a for a in e.get("anchors", ()) if a.get("mk") == "android_pod"]
                order = [c for c, k in mix for _ in range(k)]
                rng.shuffle(order)
                for i, a in enumerate(pods):
                    if rng.random() > 0.9:
                        continue
                    cls = ("nandroid", "fembot", "labor", "basic")[i] if i < 4 else order[i % len(order)]
                    d = self.unit(cls, "sale", own)
                    c, f = a["p"], int(a.get("f", 2)) & 3
                    d["pod"] = [c[0] + 0.5, c[1] + 0.08, c[2] + 0.5, round(MC.yaw_of(f), 3)]
                    self.put(d, d["pod"][:3], d["pod"][3])
                self.racks(e, "sale", 0.7)
            elif e.get("store") == "android_recycler":
                self.racks(e, "scrap", 0.86)
                if e.get("arch") in PL_ARCH:
                    self.m.plants.start(e)                       # (a whole works: everybody on its hooks, belts and shelves, and those who run it)

    def racks(self, e, role, p):
        rng = self.rng
        for a in e.get("anchors", ()):
            if a.get("mk") != "android_rack":
                continue
            c = tuple(int(v) for v in a["p"])
            self.m.fix[c] = {"k": "android_rack", "f": int(a.get("f", 2)) & 3, "aid": None, "own": e.get("owner") or "town:%s" % self.t["id"]}
            if rng.random() < p:
                rack_one(self.m, self.t, e, c, rng, 0.0, role=role, town=self)

    def run(self):
        for fn in (self.the_works, self.staff, self.maids, self.rounds, self.errands, self.machines, self.street_machines, self.strays):
            try:
                fn()
            except Exception:
                errors.report("androids: %s of %s" % (fn.__name__, self.t.get("name")))
        return self.n


def rack_one(m, t, e, c, rng, now, role="scrap", town=None):
    """A head onto a rack: at a recycler's with a day on its tag; at a factory's waiting for a body somebody has ordered."""
    from .works import PRESS_DAYS
    T = town or Town(m, t)
    c = tuple(int(v) for v in c)
    f = (m.fix.get(c) or {}).get("f", 2)
    cls = _wpick(rng, HEADS)
    own = "shop:%s" % e["key"]
    if role == "sale":
        d = T.unit(cls, "sale", own, form="head")
        d["android"]["at"] = {"m": "android_rack", "p": list(c), "f": f, "t": round(now, 1), "by": None}
        d["android"]["against"] = False
        d["backstory"] = MK.story(rng, d, t, m.s.hist, "sale") + " There is no body yet: somebody has to order one."
    else:
        d = T.machine_head("android_rack", c, f, own, wear=1.25, days=rng.uniform(0.2, 5.0), role=rng.choice(("shop", "laborer", "maid", "clerk", "stage", "porter")))
        d["android"]["hist"][-1] = [now - rng.uniform(0.2, 5.0) * DAY, "body sold by weight; head put on the rack with a day on the tag"]
        d["backstory"] = MK.story(rng, d, t, m.s.hist, "scrap") + " There is a tag tied through %s jaw with a day of the week on it." % ("her" if cls in ("nandroid", "fembot") else "its")
        m.works.state(e["key"], "recycler")["doom"][d["id"]] = round(now + DAY * rng.uniform(*PRESS_DAYS), 1)
    d["android"]["wired"] = True
    m.register(d, MC.neck("android_rack", c, f), MC.yaw_of(f))
    T.n += 1
    m.fix.setdefault(c, {"k": "android_rack", "f": f, "own": own})["aid"] = d["id"]
    if m.s.world.get(*c) == MC.BLOCK["android_rack"]:
        t_ = MC.tile("android_rack", f, m.fix[c].get("own"))
        t_.update({"occ": d["id"], "look": P.look(d["android"]["parts"]["head"]), "name": d["first"]})
        m.s.world.update_tile(c[0], c[1], c[2], t_)
    return d


def town(m, t):
    """A town gets its androids."""
    T = Town(m, t)
    n = T.run()
    n += wild(m, t)
    m.towns[t["id"]] = {"n": n, "t": round(m.now(), 1)}
    return n


def wild(m, t):
    """Beyond the last houses: what walked out, or was driven out and left."""
    rng = random.Random(hash64(m.s.seed, "wild androids", t["id"]))
    if rng.random() > 0.3 * min(1.0, float(t.get("androids") or 0)) + 0.06:
        return 0
    wm = m.s.wm
    for _ in range(14):
        a = rng.random() * math.tau
        r = t["r"] * rng.uniform(1.3, 2.2) + 14
        x, z = int(t["x"] + math.cos(a) * r), int(t["z"] + math.sin(a) * r)
        if not (24 < x < wm.size - 24 and 24 < z < wm.size - 24):
            continue
        h, _, info = wm.column(x, z)
        info = info or {}
        if any(info.get(k) is not None for k in ("water", "site", "lava")) or info.get("ice") or h <= 48:
            continue
        T = Town(m, t)
        T.rng = rng
        T.wealth = min(T.wealth, 0.3)
        cls = _wpick(rng, {"basic": 5, "fembot": 4, "nandroid": 3, "labor": 4})
        form = "head" if rng.random() < 0.45 else "whole"
        d = T.unit(cls, "stray", None, form=form, wear=1.2)
        d["android"]["gov"] = round(d["android"]["gov"] * rng.uniform(0.0, 0.6), 3)
        d["android"]["hist"].append([-rng.uniform(3, 300) * DAY, rng.choice(("left by the road outside %s", "walked out of %s and was not followed", "driven out past %s and told to wait"))
                                     % (t.get("name") or "town")])
        d["town"] = t["id"]
        if form == "head":
            d.setdefault("body", {})["charge"] = round(rng.uniform(0.1, 0.8), 2)
            d["android"]["rest"] = rng.choice(([0.0, 1.5], [-1.35, 0.2], [0.0, 0.0]))
        T.put(d, [x + 0.5, h + 1.05, z + 0.5], rng.uniform(-3, 3))
        return 1
    return 0


__all__ = ["town", "wild", "rack_one", "Town", "B"]

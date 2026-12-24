"""The ways people make: lanes a town grows along, and the high roads between places (generation 4; build/growth.py lays them out).

A way is kept with its town - a lane in state["lanes"], a road in state["road_plans"] - and holds everything about itself:
  id, kind ("lane", "road", "path"), name, c (its middle line: [x, z, level in half blocks, bridge?]), w (how wide each side of it),
  mats ([[from which cell, what it is surfaced with]]: the stone ran out here, and they went on in gravel), n (how far it has got, in
  cells), status ("survey", "planned", "building", "done"), lamps, spurs (the steps from the doors of its houses).

What happens to it:
  * the council stakes it: where, and why there, is weighed up over a few ticks (growth.stake, with the town's own SiteNet);
  * the town's builders lay it, a pace at a time, walking to its head with whoever will come (ai/roadgang.py): what lies in the way is
    felled and dug, dips are filled, steps laid where it climbs, a deck and rails put over water.  Where nobody is looking they get on
    with it all the same (`step`);
  * it goes down in the loaded world as it is laid, and into every other chunk when that is next loaded (`on_chunk`);
  * the lots along it can be built on once it has reached them (`reached`), and when a house stands there its step is laid out to it.

Nothing anybody built is ever cut through: a way stops at a wall, and goes on behind it.
"""
import math
import random
import time

from ..core import errors, pools
from ..core.rng import hash64, clamp
from ..world import blocks as B, kit as K
from ..build import growth as G
from . import sitework as SW

BUDGET = 0.003               # game-thread seconds a tick for laying out
CUT = 24                     # so high above a way what stands in the way is looked for
LOGS, LEAVES = SW.LOGS, SW.LEAVES
WATERS = {B.bid("water"), B.bid("ice")}
SNOW, GRAVEL = B.bid("snow_layer"), B.bid("gravel")
RAIL = {"hearth": ("iron_rail", "oak"), "iron": ("iron_rail", "cast_iron"), "sun": ("balustrade", "sandstone"), "frost": ("iron_rail", "pine"), "verdant": ("iron_rail", "bamboo"),
        "aurelian": ("balustrade", "limestone"), "meridian": ("iron_rail", "steel"), "ashen": ("iron_rail", "rust"), "stone": ("balustrade", "granite"), "neo": ("iron_rail", "black_lacquer"),
        "elder": ("balustrade", "ancient")}
HOLD = {"hearth": "cobblestone", "iron": "bricks", "sun": "sandstone_bricks", "frost": "stone_bricks", "verdant": "mossy_cobblestone", "aurelian": "limestone_bricks", "meridian": "concrete_gray",
        "ashen": "rusted_iron", "stone": "basalt_bricks", "neo": "stone_bricks", "elder": "ancient_bricks"}
# what a cell of a way takes from the stores, and what they use when there is none of that left
NEEDS = {"asphalt": ("stone", 0.5, "gravel"), "cobble_road": ("stone", 0.6, "gravel"), "gravel": ("stone", 0.25, "path"), "sandstone": ("stone", 0.3, "path"), "sandstone_bricks": ("stone", 0.6, "sandstone"),
         "cracked_earth": (None, 0.0, None), "path": (None, 0.0, None)}
TRADES = ("builder", "mason", "laborer", "carpenter")
RATE = 14.0 / 50.0           # cells a game second a town lays with nobody looking, at its best (50 s: an hour)


def _may_cut(v):
    """Ground and what grows on it: what a road gang may dig away.  (Never what somebody built.)"""
    return not v or v in _CUTS


_CUTS = {b_["id"] for b_ in B.BLOCKS if "natural" in b_["tags"] or b_["replaceable"] or b_["shape"] == "cross" or b_["name"] in ("tall_grass", "fern", "flower", "grass_tip", "dead_bush", "berry_bush")}
_CUTS -= {B.bid(n) for n in ("bedrock", "scrap_heap", "bone_block") if n in B.BY_NAME}
_CUTS |= {b_["id"] for b_ in B.BLOCKS if b_["name"].endswith("_ore")}
_WAY = {b_["id"] for b_ in B.BLOCKS if "road" in b_["tags"] and b_["shape"] in ("cube", "slab", "farmland")}
_FIRM = [bool(b_["solid"]) and b_["shape"] in ("cube", "farmland") and b_["id"] not in LEAVES for b_ in B.BLOCKS]


def street_net(town, seed):
    """(in a worker process) The streets of a town as planned: {(x, z): level in half blocks}."""
    from ..build.city_engine import plan_town
    p = plan_town(town, seed)
    sy = p.get("sy") or {}
    y = 2 * int(p["y"])
    return town["id"], {c: sy.get(c, y) for c in p["streets"]}


class RoadWorks:
    def __init__(self, session):
        self.s = session
        self.enabled = int(getattr(session.wm, "worldgen", 1) or 1) >= 4
        self.rng = random.Random(hash64(session.seed, "roadworks"))
        self.land = None
        self.jobs = []               # [what, generator, done(result)]
        self.nets = {}               # town id -> {(x, z): level}: the streets of the towns something is being laid out from
        self._fut = {}
        self._wise = {}              # town id -> (what it was made of, ai/streetwise.Streets)
        self._cells = {}             # way id -> {chunk: [(i, x, z, level, how far out, bridge)]}
        self._spots = {}             # chunk -> [(town id, way id)]
        self._dirty = True
        self.t = 0.0
        self.stats = {"lanes": 0, "roads": 0, "cells": 0, "bridges": 0, "trees": 0}
        if self.enabled:
            session.chunk_hooks.append(self.on_chunk)

    # ================================================================== keeping them
    def ways(self, tid):
        st = self.s.townreg.state.get(tid) or {}
        return (st.get("lanes") or []) + [p for p in st.get("road_plans") or () if p.get("c")]

    def find(self, tid, wid):
        return next((w for w in self.ways(tid) if w["id"] == wid), None)

    def reached(self, e):
        """Has the lane a lot lies on got as far as its door?  (Any other lot: yes.)"""
        if not e.get("lane"):
            return True
        w = self.find(e["key"].split(":")[0], e["lane"])
        return w is None or w.get("status") == "done" or w.get("n", 0) >= e.get("lane_i", 0) + 5

    def cells(self, w):
        v = self._cells.get(w["id"])
        if v is None or v[0] != len(w["c"]):
            by = {}
            for (x, z), (h, i, d, br) in G.spread(w).items():
                by.setdefault((x >> 4, z >> 4), []).append((i, x, z, h, d, br))
            for q in by.values():
                q.sort()
            v = self._cells[w["id"]] = (len(w["c"]), by)
        return v[1]

    def _index(self):
        self._spots = {}
        for tid in self.s.townreg.state:
            for w in self.ways(tid):
                keys = set(self.cells(w))
                for sp in (w.get("spurs") or {}).values():
                    keys |= {(c[0] >> 4, c[1] >> 4) for c in sp}
                for l_ in w.get("lamps") or ():
                    keys.add((l_[0] >> 4, l_[1] >> 4))
                for k in keys:
                    self._spots.setdefault(k, []).append((tid, w["id"]))
        self._dirty = False

    def touched(self):
        self._dirty = True

    # ================================================================== the streets that are there
    def net(self, tid):
        """The streets of a town as they were planned, with their levels - or None while they are being looked up (a worker process:
        planning a city takes a second or two)."""
        v = self.nets.get(tid)
        if v is not None:
            return v
        t = self.s.town_by_id.get(tid)
        if t is None:
            return {}
        if t.get("born"):
            v = self.nets[tid] = self._green(t)
            return v
        f = self._fut.get(tid)
        reg = self.s.townreg
        if f is None:
            if reg.wake_pool is None:
                import concurrent.futures as cf
                import multiprocessing
                try:
                    reg.wake_pool = cf.ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"), initializer=pools.watch_parent)
                except Exception:
                    reg.wake_pool = cf.ThreadPoolExecutor(max_workers=1)
            try:
                self._fut[tid] = reg.wake_pool.submit(street_net, t, self.s.seed)
            except Exception:
                reg._retire_wake_pool()
            return None
        if not f.done():
            return None
        self._fut.pop(tid, None)
        try:
            v = f.result()[1]
        except Exception as e:
            print("the streets of %s: %s" % (tid, e))
            v = street_net(t, self.s.seed)[1]
        if len(self.nets) > 8:
            self.nets.pop(next(iter(self.nets)))
        self.nets[tid] = v
        return v

    def streetwise(self, tid):
        """The streets of a town as those who live there know them, to find their way by (ai/streetwise.py): the planned ones and as much
        as is laid of the lanes since.  None while they are being looked up."""
        v = self.net(tid)
        if v is None:
            return None
        ws = self.ways(tid)
        key = (id(v), len(v), sum(int(w.get("n", 0)) // 12 for w in ws))
        s = self._wise.get(tid)
        if s is None or s[0] != key:
            from ..ai.streetwise import Streets
            cells = dict(v)
            for w in ws:
                n = int(w.get("n", 0))
                for c, q in G.spread(w).items() if n else ():
                    if q[1] < n:
                        cells.setdefault(c, q[0])
            if len(self._wise) > 8:
                self._wise.pop(next(iter(self._wise)))
            s = self._wise[tid] = (key, Streets(cells))
        return s[1]

    def _green(self, t):
        """A village that was born while the world ran began as a green with a fire on it: its middle."""
        h = 2 * int(t["h"])
        x, z = int(t["x"]), int(t["z"])
        return {(x + dx, z + dz): h for dx in range(-5, 6) for dz in range(-5, 6) if dx * dx + dz * dz <= 27}

    # ================================================================== laying out
    def busy(self, what):
        return any(j[0] == what for j in self.jobs)

    def _job(self, what, gen, done):
        self.jobs.append([what, gen, done])

    def finish(self, timeout=30.0):
        """Every layout in hand, to its end (tests, the admin)."""
        t0 = time.time()
        while self.jobs and time.time() - t0 < timeout:
            self._work(0.2)
            if self.jobs and self._fut:
                time.sleep(0.02)

    def _work(self, budget):
        t0 = time.perf_counter()
        while self.jobs and time.perf_counter() - t0 < budget:
            j = self.jobs[0]
            try:
                r = next(j[1])
                if r == "wait":                                 # (for a town's streets: the others meanwhile)
                    self.jobs.append(self.jobs.pop(0))
                    if all(q[1].gi_frame is not None for q in self.jobs) and len(self.jobs) == 1:
                        return
                    return
            except StopIteration as e:
                self.jobs.pop(0)
                try:
                    j[2](e.value)
                except Exception:
                    errors.report("laying out a way")
            except Exception:
                self.jobs.pop(0)
                errors.report("looking for a way", what=j[0])

    def _land(self):
        if self.land is None:
            self.land = G.Land(self.s.wm)
        return self.land

    def _taken(self, tid, net, more=()):
        """Is any of a rectangle built on, staked, a street, a way - or ground nobody builds on?"""
        reg = self.s.townreg
        others = [t for t in self.s.towns if t["id"] != tid]
        me = self.s.town_by_id.get(tid) or {}
        lanes = [G.spread(w) for w in self.ways(tid)]
        pois = [(p["x"], p["z"]) for p in (getattr(self.s.wm, "pois", None) or []) if abs(p["x"] - me.get("x", 0)) < 400 and abs(p["z"] - me.get("z", 0)) < 400]
        near = [o for o in others if math.hypot(o["x"] - me.get("x", 0), o["z"] - me.get("z", 0)) < 600]
        H = getattr(self.s, "hollow", None)

        def taken(x0, z0, x1, z1):
            for gx in range(x0 // 32, x1 // 32 + 1):
                for gz in range(z0 // 32, z1 // 32 + 1):
                    for key in reg.grid.get((gx, gz), ()):
                        e = reg.by_key[key]
                        if not (e["x1"] < x0 or e["x0"] > x1 or e["z1"] < z0 or e["z0"] > z1):
                            return True
            cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
            if any(math.hypot(o["x"] - cx, o["z"] - cz) < o["r"] * 1.15 + 14 for o in near) or any(math.hypot(px - cx, pz - cz) < 34 for px, pz in pois):
                return True
            if H is not None:
                from ..hollow import hooks as HK
                try:
                    if HK.hive_near(H, (cx, 60.0, cz), 40.0):
                        return True
                except Exception:
                    pass
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    if (x, z) in net or any((x, z) in ln for ln in lanes):
                        return True
            return any(not (m[2] < x0 or m[0] > x1 or m[3] < z0 or m[1] > z1) for m in more)
        return taken

    def _shut(self, x, z):
        """Does a house stand on a cell, or within two paces of it?  (A green is there to be walked over.)"""
        reg = self.s.townreg
        for a, c in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)):
            e = reg.building_at(x + a, z + c)
            if e is not None and not e.get("green"):
                return True
        return False

    # ------------------------------------------------------------------ a new lane
    def want_lots(self, t, st):
        """The town is full: the council looks for ground.  (Asked again and again until there is some.)"""
        tid = t["id"]
        if not self.enabled or t.get("destroyed") or t.get("hidden") or self.busy("lane:" + tid):
            return False
        now = self.s.clock.t
        if now < st.get("stake_t", -1e18):
            return False
        lanes = st.setdefault("lanes", [])
        if any(w.get("status") != "done" for w in lanes) or len(lanes) >= {"hamlet": 5, "village": 7}.get(t.get("type"), 9):
            return False
        st["stake_t"] = now + 600.0
        self._job("lane:" + tid, self._stake(t, st), lambda res, t=t, st=st: self._staked(t, st, res))
        return True

    def _starts(self, t, st, net, rng):
        """Where a lane could set off: the ends of the streets on every side, and along the lanes there are."""
        reg = self.s.townreg
        out = []
        for f, (dx, dz) in enumerate(G.NEIGH):
            best = {}
            for (x, z), h in net.items():
                lat = (z if dx else x) // 9
                along = x * dx + z * dz
                if lat not in best or along > best[lat][0]:
                    best[lat] = (along, x, z, h)
            ends = sorted(best.values(), reverse=True)
            edge = [q for q in ends if not self._shut(q[1] + dx * 4, q[2] + dz * 4) and not self._shut(q[1] + dx * 9, q[2] + dz * 9)]
            rng.shuffle(edge)
            out += [(q[1], q[2], q[3], f) for q in edge[:4]]
        for w in st.get("lanes") or ():
            c = w["c"]
            if w["kind"] != "lane" or len(c) < 8:
                continue
            e, p = c[-1], c[max(0, len(c) - 6)]
            dx, dz = e[0] - p[0], e[1] - p[1]
            f = (1 if dx > 0 else 3) if abs(dx) >= abs(dz) else (2 if dz > 0 else 0)
            out.append((e[0], e[1], e[2], f))
            for i in range(14, len(c) - 4, 12):
                for g in ((f + 1) & 3, (f + 3) & 3):
                    q = (c[i][0] + G.NEIGH[g][0] * 6, c[i][1] + G.NEIGH[g][1] * 6)
                    if not c[i][3] and reg.building_at(*q) is None:
                        out.append((c[i][0], c[i][1], c[i][2], g))
        rng.shuffle(out)
        # the ones nearest the square first, but not only those
        out.sort(key=lambda q: math.hypot(q[0] - t["x"], q[1] - t["z"]) * (0.6 + 0.8 * rng.random()))
        return out[:14]

    def _stake(self, t, st):
        while True:
            net = self.net(t["id"])
            if net is not None:
                break
            yield "wait"
        yield None
        from ..ai import buildmind4 as BM4
        rng = random.Random(hash64(self.s.seed, "stake", t["id"], len(st.get("lanes") or ()), int(self.s.clock.t // 600)))
        land = self._land()
        mind = BM4.site_net(self.s.townreg, t)
        taken = self._taken(t["id"], net)

        def bar(x, z):
            return self._shut(x, z)
        starts = self._starts(t, st, net, rng)
        yield None
        used = set(net)
        for q in self.ways(t["id"]):
            used.update(G.spread(q))
        tier = float(t.get("wealth", 0.4))
        wide = (12, 16) if tier > 0.6 else (11, 14) if tier > 0.3 else (10, 12)
        res = yield from G.stake(land, starts, taken, rng, t["x"], t["z"], t.get("r", 40), mind.lane, bar=bar, used=used, lots_kw={"wide": wide, "deep": (14, 17), "most": 10}, want=3)
        if res is None:                                          # (steep or crowded country: fewer houses, steeper steps, and they are content)
            res = yield from G.stake(land, starts, taken, rng, t["x"], t["z"], t.get("r", 40), mind.lane, bar=bar, used=used, length=(24, 40), lots_kw={"wide": (10, 12), "deep": (13, 15), "most": 6, "max_fall": 8.0}, want=1)
        return res

    def _staked(self, t, st, res):
        tid = t["id"]
        if res is None:
            st["stake_t"] = self.s.clock.t + 3 * 1200.0
            return None
        lanes = st.setdefault("lanes", [])
        reg = self.s.townreg
        rng = random.Random(hash64(self.s.seed, "lane", tid, len(lanes)))
        wealth, tech = float(t.get("wealth", 0.4)), reg.tech_of(t)
        tier = clamp(wealth * 3.6, 0, 4)
        w = res["way"]
        w.update({"id": "%s/w%d" % (tid, len(lanes) + 1), "kind": "lane", "name": G.lane_name(rng, t.get("culture", "hearth"), w, {q.get("name") for q in lanes}), "n": 0.0, "status": "planned",
                  "t": round(self.s.clock.t, 1), "mats": [[0, self._surface(t, tech, 1 if tier >= 1 else 0)]], "culture": t.get("culture"), "score": res["score"], "f": res["f"], "why": res["why"],
                  "lamps": G.lamps(w, t.get("culture", "hearth"), tier, tech), "spurs": {}, "lots": []})
        lst = reg.buildings.setdefault(tid, [])
        k0 = sum(1 for e in lst if e.get("lane"))
        quarter = "slum" if wealth < 0.18 else "workers_quarter" if wealth < 0.42 else "garden_suburb" if wealth > 0.66 else "residential"
        district = "poor" if wealth < 0.42 else "rich" if wealth > 0.74 else "residential"
        needs = len(reg._town_needs(t, st)[0]) if hasattr(self.s, "npcs") else 0
        for k, l_ in enumerate(res["lots"]):
            shop = needs > 0 and k < min(2, needs)
            e = {"key": "%s:n%d" % (tid, k0 + k), "kind": "lot", "store": None, "label": None, "name": None, "district": "commercial" if shop else district, "quarter": "high_street" if shop else quarter,
                 "tier": int(round(tier)), "rot": l_["rot"], "x0": l_["x0"], "z0": l_["z0"], "x1": l_["x1"], "z1": l_["z1"], "y": l_["y"], "owner_family": None, "status": "lot", "owner": None,
                 "residents": [], "anchors": [], "rooms": [], "beauty": 0.0, "value": round(60.0 + 160.0 * max(0.0, res["score"]), 1), "lane": w["id"], "lane_i": l_["i"], "fall": l_["fall"]}
            reg.add_entry(tid, e)
            w["lots"].append(e["key"])
        lanes.append(w)
        self.stats["lanes"] += 1
        self._dirty = True
        reg._log(t, "%s: a new lane, %s (%d paces, %d lots) - %s" % (t["name"], w["name"], len(w["c"]), len(w["lots"]), w["why"]))
        st["history"].append({"t": self.s.clock.t, "text": "%s was staked out: ground for %d houses" % (w["name"], len(w["lots"]))})
        if hasattr(self.s, "npcs"):
            self.s.npcs.swarm.deposit(tid, (w["c"][0][0], w["c"][0][2] >> 1, w["c"][0][1]), "build", 3.0)
        return w

    @staticmethod
    def _surface(t, tech, level):
        from ..build.city_engine import _street_material
        return B.BLOCKS[_street_material(float(tech), t.get("culture") or "hearth", level)]["name"]

    # ------------------------------------------------------------------ a high road
    def plan_road(self, tid, disc, pts, name=None):
        """A road from a town toward somewhere found, along pts ([[x, z]]: a traveller's route): laid out in detail over the next
        seconds, then built.  Returns its record at once (status "survey")."""
        t = self.s.town_by_id[tid]
        st = self.s.townreg.state[tid]
        plans = st.setdefault("road_plans", [])
        tech = self.s.townreg.tech_of(t)
        p = {"id": "%s/r%d" % (tid, len(plans) + 1), "kind": "road", "to": disc["key"], "name": name or disc["name"], "pts": pts, "w": 1, "mat": self._surface(t, tech, 1), "len": 0.0, "built": 0.0, "n": 0.0,
             "status": "survey", "t": round(self.s.clock.t, 1), "skip": 0, "culture": t.get("culture"), "spurs": {}}
        plans.append(p)
        self.stats["roads"] += 1
        self._job("road:" + p["id"], self._survey_road(t, p, disc), lambda res, t=t, p=p: self._surveyed(t, p, res))
        return p

    def _survey_road(self, t, p, disc):
        while True:
            net = self.net(t["id"])
            if net is not None:
                break
            yield "wait"
        other = self.s.town_by_id.get(str(disc.get("id"))) if disc.get("kind") in ("town", "hidden_town") else None
        far = {}
        if other is not None and not other.get("hidden"):
            while True:
                far = self.net(other["id"])
                if far is not None:
                    break
                yield "wait"
        yield None
        pts = [tuple(q) for q in p["pts"]]

        def edge(net_, at, frm):
            """The street cell a road leaves (or reaches) a town by: the last one on the way toward frm."""
            ux, uz = frm[0] - at[0], frm[1] - at[1]
            L = math.hypot(ux, uz) or 1.0
            ux, uz = ux / L, uz / L
            best = None
            for (x, z), h in net_.items():
                a, c = (x - at[0]) * ux + (z - at[1]) * uz, abs((x - at[0]) * -uz + (z - at[1]) * ux)
                sc = a - c * 1.6
                if best is None or sc > best[0]:
                    best = (sc, x, z, h)
            return best
        first = last = None
        r0 = t.get("r", 40)
        aim = next((q for q in pts if math.hypot(q[0] - t["x"], q[1] - t["z"]) > r0 * 1.25 + 10), pts[-1])
        if net:
            e = edge(net, (t["x"], t["z"]), aim)
            first = e[3]
            pts = [(e[1], e[2])] + [q for q in pts if math.hypot(q[0] - t["x"], q[1] - t["z"]) > r0 * 1.25 + 10]
        if far:
            r1 = other.get("r", 40)
            back = [q for q in pts[1:] if math.hypot(q[0] - other["x"], q[1] - other["z"]) > r1 * 1.25 + 10]
            e = edge(far, (other["x"], other["z"]), back[-1] if back else pts[0])
            last = e[3]
            pts = pts[:1] + back + [(e[1], e[2])]

        def bar(x, z):
            return self._shut(x, z)
        land = self._land()
        cells = yield from G.ribbon(land, pts, reach=14, climb=1.2, turn=0.9, bar=bar)
        if not cells:
            cells = yield from G.ribbon(land, pts, reach=20, climb=0.8, turn=0.7)
        if not cells or len(cells) < 12:
            return None
        hs, br = G.levels(land, cells, first=first, last=last)
        yield None
        w = G.way(cells, hs, br, p["w"])
        k = next((i for i, c in enumerate(w["c"]) if (c[0], c[1]) not in net), 0)
        w["c"] = w["c"][k:]
        if far:
            j = next((i for i, c in enumerate(w["c"]) if (c[0], c[1]) in far), len(w["c"]))
            w["c"] = w["c"][:max(8, j)]
        return w

    def _surveyed(self, t, p, w):
        if w is None:
            p["status"] = "done"
            p["note"] = "no way through"
            return
        p["c"] = w["c"]
        p["len"] = float(len(w["c"]))
        p["mats"] = [[0, p["mat"]]]
        p["pts"] = [[c[0], c[1]] for c in w["c"][::12]] + [[w["c"][-1][0], w["c"][-1][1]]]
        tier = clamp(float(t.get("wealth", 0.4)) * 3.6, 0, 4)
        # lamps for as far as the town's light goes, then only a marker now and then
        p["lamps"] = [l_ for l_ in G.lamps(w, t.get("culture", "hearth"), tier, self.s.townreg.tech_of(t), every=17) if math.hypot(l_[0] - t["x"], l_[1] - t["z"]) < t.get("r", 40) * 1.2 + 90]
        p["status"] = "planned"
        self._dirty = True

    # ================================================================== making it
    def gang(self, w):
        """Who is at work on it: {npc id: until when they are counted}."""
        now = self.s.clock.t
        g = w.get("gang") or {}
        act = self.s.npcs.active if hasattr(self.s, "npcs") else {}
        g = {k: v for k, v in g.items() if v > now and k in act}
        if g:
            w["gang"] = g
        else:
            w.pop("gang", None)
        return g

    def head(self, w):
        """The next cell of its middle line: (index, x, z, y one stands at, level)."""
        i = min(int(w.get("n", 0)), len(w["c"]) - 1)
        c = w["c"][i]
        return i, c[0], c[1], (c[2] >> 1) + 1, c[2]

    def site_for(self, n):
        """What a builder of this town could go and lay now: a way whose head is in the loaded world and within reach, or None."""
        best = None
        for w in self.ways(n.town):
            if w.get("status") not in ("planned", "building") or not w.get("c"):
                continue
            i, x, z, y, _h = self.head(w)
            if (x >> 4, z >> 4) not in self.s.world.chunks:
                continue
            d = math.hypot(x - n.pos[0], z - n.pos[2])
            if d > 110.0 or len(self.gang(w)) >= 5 and n.id not in self.gang(w):
                continue
            sc = d + (40.0 if w["kind"] == "road" else 0.0)
            if best is None or sc < best[0]:
                best = (sc, w)
        return best[1] if best else None

    def _stuff(self, tid, w, i):
        """What cell i is surfaced with: what was meant for it, if the stores have it - or the next best there is (and it is written
        down from where: w["mats"])."""
        name = w["mats"][-1][1]
        st = self.s.townreg.state.get(tid) or {}
        stock = st.get("stock") or {}
        br = w["c"][i][3]
        if br:
            res = "wood" if stock.get("wood", 0) >= stock.get("stone", 0) * 0.5 else "stone"
            stock[res] = max(0.0, stock.get(res, 0) - 0.8)
            return
        meant = w["mats"][0][1]
        want = meant if name != meant and stock.get((NEEDS.get(meant) or ("stone",))[0] or "stone", 0) > 40.0 else name        # (there is stone again)
        for _ in range(4):
            res, k, alt = NEEDS.get(want, (None, 0.0, None))
            if res is None or stock.get(res, 0) >= k:
                if res:
                    stock[res] = round(stock[res] - k, 2)
                break
            want = alt or "path"
        if want != name:
            w["mats"].append([i, want])

    def advance(self, tid, w, k=1.0):
        """k more cells of it are done (what is loaded of them, laid)."""
        if w.get("status") == "done" or not w.get("c"):
            return 0
        a = int(w.get("n", 0))
        w["n"] = min(float(len(w["c"])), float(w.get("n", 0)) + k)
        e = int(w["n"])
        for i in range(a, e):
            self._stuff(tid, w, i)
        w["status"] = "building"
        if w.get("kind") == "road":
            w["built"] = round(w["n"], 1)
        if e > a:
            self.lay(tid, w, a, e)
        if w["n"] >= len(w["c"]):
            self._made(tid, w)
        return e - a

    def _made(self, tid, w):
        w["status"] = "done"
        w.pop("gang", None)
        t = self.s.town_by_id.get(tid) or {}
        st = self.s.townreg.state.get(tid) or {}
        if w["kind"] == "road":
            w["built"] = w["len"]
            self.s.director.post("The road from %s to %s is finished." % (t.get("name", "a town"), w["name"]), "construction", tid)
        else:
            st.setdefault("history", []).append({"t": self.s.clock.t, "text": "%s was finished" % w["name"]})
            self.s.townreg._log(t, "%s: %s is finished" % (t.get("name"), w["name"]))
        if any(c[3] for c in w["c"]):
            self.stats["bridges"] += 1

    # ------------------------------------------------------------------ the ground itself
    def _name_at(self, w, i):
        name = w["mats"][0][1]
        for k, m in w["mats"]:
            if k > i:
                break
            name = m
        return name

    def lay(self, tid, w, a, e, only=None):
        """Cells a..e of the middle line and what goes with them, wherever the world is loaded (only: in that chunk).  Returns the blocks
        changed."""
        done = 0
        by = self.cells(w)
        world = self.s.world
        cult = w.get("culture") or "hearth"
        for key in ([only] if only is not None else list(by)):
            if world.get_chunk(*key) is None:
                continue
            for (i, x, z, h, d, br) in by.get(key, ()):
                if a <= i < e:
                    done += self._cell(tid, w, i, x, z, h, d, br, cult)
        for own, sp in (w.get("spurs") or {}).items():
            for (x, z, h, i) in sp:
                if a <= i < e and (only is None or (x >> 4, z >> 4) == only) and world.get_chunk(x >> 4, z >> 4) is not None:
                    done += self._cell(tid, w, i, x, z, h, 0, 0, cult, own)
        for l_ in w.get("lamps") or ():
            if (only is None or (l_[0] >> 4, l_[1] >> 4) == only) and world.get_chunk(l_[0] >> 4, l_[1] >> 4) is not None:
                i = min(range(len(w["c"])), key=lambda q: abs(w["c"][q][0] - l_[0]) + abs(w["c"][q][1] - l_[1])) if len(l_) < 7 else l_[6]
                if len(l_) < 7:
                    l_.append(i)
                if a <= i < e:
                    done += self._stand(tid, l_)
        self.stats["cells"] += done
        return done

    def _cell(self, tid, w, i, x, z, h, d, br, cult, own=None):
        """One cell of a way brought to its level.  0 if somebody's work is in the way (it is left alone).  own: the house whose step out
        to the lane this is - across the front of its own lot, where the hill stands higher than its door or a tree stands before it."""
        world, reg = self.s.world, self.s.townreg
        e = reg.building_at(x, z)
        if e is not None and e.get("status") != "lot" and not e.get("green") and e.get("key") != own:
            return 0
        y, odd = h >> 1, h & 1
        get, cause = world.get, ("construction", w["id"])
        name = self._name_at(w, i)
        mat = B.bid(name)
        if br:                                                   # (a deck: planks where the road is a track, stone where it is paved)
            mat = B.PLANKS["oak"] if name in ("path", "gravel", "cracked_earth") else B.bid("stone_bricks")
        top = B.STEP_OF.get(mat) if odd else 0
        cur, over = get(x, y, z), get(x, y + 1, z)
        if cur == mat and (over == top or not odd and (not over or over == SNOW)):
            return 0
        if cur in _WAY and cur != GRAVEL and not br and (not over or over == SNOW or over in _WAY):
            return 0                                             # (another road's crossing: as it is)
        # is it anybody's?
        up = world.surface_y(x, z) or y
        for yy in range(y, min(max(up, y + 3), y + CUT) + 1):
            v = get(x, yy, z)
            if v and v not in _CUTS and v not in _WAY and not (yy > y + 4 and v in LEAVES):
                return 0
        n = 0
        st = reg.state.get(tid) or {}
        # what stands on it comes down
        for yy in range(y + 1, min(max(up, y + 3), y + CUT) + 1):
            v = get(x, yy, z)
            if v in LOGS:
                logs, leaves = SW.tree(world, x, yy, z)
                for c in list(leaves) + list(logs):
                    world.set(c[0], c[1], c[2], 0, 0, cause)
                n += len(logs)
                self.stats["trees"] += 1
                if st.get("stock") is not None:
                    st["stock"]["wood"] = st["stock"].get("wood", 0.0) + len(logs) * 1.5
        head = y + 3 + odd
        solid_top = up
        for yy in range(y + 1 + odd, min(max(solid_top, head), y + CUT) + 1):
            v = get(x, yy, z)
            if v and (v in _CUTS or v in _WAY) and (yy <= head or v not in LEAVES) and v not in WATERS:
                world.set(x, yy, z, 0, 0, cause)
                n += 1
        if br:
            self._deck(w, i, x, z, y, odd, d, mat, cult, cause)
        else:
            # made good underneath
            hold = None
            for yy in range(y - 1, max(2, y - 14), -1):
                v = get(x, yy, z)
                if v is None or _FIRM[v] and v not in WATERS:
                    break
                hold = hold or B.bid(HOLD.get(cult, "cobblestone") if v in WATERS or (get(x, y - 3, z) or 0) in (0,) + tuple(WATERS) else "dirt")
                world.set(x, yy, z, hold, 0, cause)
                n += 1
        world.set(x, y, z, mat, 0, cause)
        if odd:
            world.set(x, y + 1, z, top or B.SLAB["stone"], 0, cause)
        elif over and over in _WAY:
            world.set(x, y + 1, z, 0, 0, cause)
        if d >= w["w"] and not br:
            self._bank(w, x, z, y, cause)
        return n + 1

    def _bank(self, w, x, z, y, cause):
        """The ground beside a way that has been cut into it, sloped back a pace so that nothing overhangs the wheels."""
        world, reg = self.s.world, self.s.townreg
        by = self.cells(w)
        for dx, dz in G.NEIGH:
            q = (x + dx, z + dz)
            if any(c[1] == q[0] and c[2] == q[1] for c in by.get((q[0] >> 4, q[1] >> 4), ())) or reg.building_at(*q) is not None:
                continue
            up = world.surface_y(*q)
            if up is None or up <= y + 1 or up > y + 9:
                continue
            for yy in range(up, y + 1, -1):
                v = world.get(q[0], yy, q[1])
                if v and v not in _CUTS or v in LOGS or v in LEAVES or v in WATERS:
                    break
                world.set(q[0], yy, q[1], 0, 0, cause)

    def _deck(self, w, i, x, z, y, odd, d, mat, cult, cause):
        """A bridge: its rails, and a pier to the bed every few paces."""
        world = self.s.world
        cells = self.cells(w)
        sides = [f for f, (dx, dz) in enumerate(G.NEIGH) if not any(q[1] == x + dx and q[2] == z + dz for q in cells.get(((x + dx) >> 4, (z + dz) >> 4), ()))]
        if len(sides) == 1 and not odd:
            rk, rm = RAIL.get(cult, ("iron_rail", "oak"))
            if not world.get(x, y + 1, z):
                world.set(x, y + 1, z, B.KIT_ID[rk], K.meta((sides[0] + 2) & 3, K.MAT_ID[rm]), cause)
        if i % 7 == 3 and d >= w["w"] and sides:
            pier = B.LOG["oak"] if mat == B.PLANKS["oak"] else B.bid(HOLD.get(cult, "stone_bricks"))
            for yy in range(y - 1, max(2, y - 26), -1):
                v = world.get(x, yy, z)
                if v is None or v and _FIRM[v] and v not in WATERS:
                    break
                world.set(x, yy, z, pier, 0, cause)

    def _stand(self, tid, l_):
        """A lamp beside the way, on a footing of its own."""
        x, z, y, f, kind, meta = l_[:6]
        world, reg = self.s.world, self.s.townreg
        e = reg.building_at(x, z)
        if e is not None and e.get("status") != "lot" and not e.get("green"):
            return 0
        bid = B.KIT_ID[kind]
        off = B.KIT_ID.get(kind + "_off")
        if world.get(x, y + 1, z) in (bid, off):
            return 0
        for yy in range(y + 1, y + 5):
            v = world.get(x, yy, z)
            if v and not _may_cut(v) or reg._body_in(x, yy, z):
                return 0
        cause = ("construction", tid)
        for yy in range(y, max(2, y - 8), -1):
            v = world.get(x, yy, z)
            if v and _FIRM[v]:
                break
            world.set(x, yy, z, B.bid("cobblestone"), 0, cause)
        up = world.surface_y(x, z) or y
        for yy in range(y + 1, min(up, y + 12) + 1):
            v = world.get(x, yy, z)
            if v and v in _CUTS and v not in LOGS:
                world.set(x, yy, z, 0, 0, cause)
        n = 3 if K.BY_KIND[kind]["conn"] == "y" else 1            # (a lamp has a post to stand on)
        for k in range(n):
            world.set(x, y + 1 + k, z, bid, meta, cause)
        return n

    # ------------------------------------------------------------------ the step before a door
    def doorstep(self, tid, e):
        """A house stands on a lane's lot: the way from its door out to the lane."""
        w = self.find(tid, e.get("lane")) if e.get("lane") else None
        o, d_ = e.get("outside"), e.get("door")
        if w is None or not o or not d_:
            return
        dx, dz = G.NEIGH[e.get("rot", 0)]
        ways = G.spread(w)
        x, z, out = int(o[0]), int(o[2]), []
        for _ in range(9):
            if (x, z) in ways:
                break
            out.append((x, z))
            x, z = x + dx, z + dz
        else:
            return
        to, i = ways[(x, z)][0], ways[(x, z)][1]
        frm = 2 * (int(o[1]) - 1)
        n = len(out) + 1
        w.setdefault("spurs", {})[e["key"]] = [[c[0], c[1], frm + int(round((to - frm) * (k + 1) / float(n))) if k else frm, i] for k, c in enumerate(out)]
        self._dirty = True
        if w.get("n", 0) > i:
            self.lay(tid, w, i, i + 1)

    # ================================================================== time
    def step(self, dt):
        if not self.enabled:
            return
        if self.jobs:
            self._work(BUDGET)
        self.t += dt
        if self.t < 4.0:
            return
        gdt, self.t = self.t * self.s.clock.scale, 0.0
        npcs = getattr(self.s, "npcs", None)
        if npcs is None:
            return
        hour = self.s.clock.hour
        for tid, st in self.s.townreg.state.items():
            if not st.get("lanes") and not st.get("road_plans"):
                continue
            t = self.s.town_by_id.get(tid)
            todo = [w for w in self.ways(tid) if w.get("status") in ("planned", "building")]
            if not todo or t is None or t.get("destroyed") or not 6.5 <= hour <= 18.5:
                continue
            w = todo[0]
            if self.gang(w):
                continue                                         # (they are at it themselves: a pace at a time, ai/roadgang.py)
            hands = sum(1 for nid in npcs.by_town.get(tid, ()) if (npcs.index.get(nid) or {}).get("prof") in TRADES and (npcs.index.get(nid) or {}).get("alive"))
            i, x, z, _y, _h = self.head(w)
            p = self.s.player.pos
            seen = math.hypot(x - p[0], z - p[2]) < 70.0
            rate = RATE * (0.35 + 0.16 * min(4, hands)) * (0.22 if seen else 1.0)           # (where the player is looking it does not lay itself)
            self.advance(tid, w, rate * gdt)

    def on_chunk(self, ch):
        """A chunk arrived: what was laid of any way there while it was away goes in."""
        if not self.enabled:
            return
        if self._dirty:
            self._index()
        key = (ch.cx, ch.cz)
        for tid, wid in self._spots.get(key, ()):
            w = self.find(tid, wid)
            if w is not None and int(w.get("n", 0)) > 0:
                try:
                    self.lay(tid, w, 0, int(w["n"]), only=key)
                except Exception:
                    errors.report("laying a way in a chunk that came", what=wid)

    def on_map(self):
        """The ways made since the world was: as far as each has got, for the map ({"pts", "mat", "name"}), of the places the player
        knows of."""
        if not self.enabled:
            return []
        like = {"asphalt": "asphalt", "cobble_road": "cobble_road", "sandstone_bricks": "cobble_road", "stone_bricks": "cobble_road", "gravel": "gravel", "sandstone": "gravel", "cracked_earth": "path"}
        out = []
        for tid in self.s.townreg.state:
            t = self.s.town_by_id.get(tid)
            if t is None or not self.s.town_known(t):
                continue
            for w in self.ways(tid):
                n = int(w.get("n", 0))
                if n >= 2 and w["kind"] != "green":
                    c = w["c"][:n]
                    out.append({"pts": [[q[0], q[1]] for q in c[::6]] + [[c[-1][0], c[-1][1]]], "mat": like.get(self._name_at(w, n - 1), "path"), "name": w["name"], "made": True})
        return out


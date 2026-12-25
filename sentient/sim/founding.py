"""Villages that are born (generation 4).

A world is made with its towns, but it does not end with them.  When a town has more people than beds, or its explorers have come home
with word of good ground - fields, timber, a seam - and there are some there who would rather begin than wait, a party of settlers
sets out: a handful of grown people with a builder among them if there is one to be had, their packs, their tents.  They travel as an
expedition does (sim/explorers.py: camps, rests, the lot; near the player they are there to be met on the road), and where the ground
is level and dry and nobody else's they stop:

  * a town record is made, of their people and their tongue, a daughter of the town they left ("born": the year); the map, the news and
    the chronicle hear of it; a road home is planned, and a trade route opened;
  * the camp goes up: tents round a fire, what they brought in chests; then a green is levelled and a first lane staked
    (sim/roadworks.py) - and from there it is a town like any other: its council decides what it needs, its builders raise it, its
    lanes lengthen as they fill;
  * those who live in tents move into the houses as they are finished, their children are sent for, others come from the crowded towns
    while there are beds; when the last tent is empty the camp is struck;
  * a camp becomes a hamlet, a hamlet a village, a village a town, by what stands there and who lives there and by nothing else.

The land is not remade for it (the chunk generator only learns of the new lots: towns' overrides): it lies as it lay.
"""
import copy
import json
import math
import os
import random

from ..core import errors
from ..core.rng import hash64, clamp
from ..persist import writer
from ..world import kit as K
from ..build import growth as G

DAY = 1200.0
HOUR = 50.0
FROM = 140.0                 # a new village lies so far from every other place (and more than half as far again as that reaches), at least
REACH = 640.0                # ... and no farther than this from the town its people come from
GROWS = (("camp", 0, 0), ("hamlet", 1, 0), ("village", 5, 8), ("town", 20, 26))          # what a place is by its houses and its people
# what a people will not settle on, and what they like best
NEVER = ("ocean", "deep_ocean", "river", "beach", "tropical_beach", "snowy_peaks", "volcanic")
LIKES = {"hearth": ("plains", "meadow", "forest", "autumn_forest", "birch_forest"), "iron": ("plains", "highlands", "forest"), "sun": ("savanna", "desert", "plains"), "frost": ("taiga", "tundra", "snowy_taiga", "alpine_meadow"),
         "verdant": ("jungle", "swamp", "bamboo_forest", "forest"), "aurelian": ("plains", "meadow", "savanna"), "meridian": ("plains", "meadow", "savanna", "birch_forest"), "ashen": ("wasteland", "badlands", "savanna"),
         "stone": ("highlands", "mountains", "alpine_meadow", "badlands"), "neo": ("cherry_grove", "bamboo_forest", "plains", "forest"), "elder": ("alpine_meadow", "giant_taiga", "dark_forest")}


class Founding:
    def __init__(self, session):
        self.s = session
        self.path = os.path.join(session.dir, "founding.json")
        self.enabled = int(getattr(session.wm, "worldgen", 1) or 1) >= 4
        self.rng = random.Random(hash64(session.seed, "founding"))
        self.next_t = session.clock.t + DAY * self.rng.uniform(1.2, 3.0)
        self.t = 0.0
        self.stats = {"sent": 0, "founded": 0, "joined": 0, "lost": 0}

    # ------------------------------------------------------------------ keeping it
    def save(self):
        writer.write_json(self.path, {"next_t": self.next_t, "stats": self.stats})

    def restore(self):
        writer.flush()
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                d = json.load(f)
            self.next_t = float(d.get("next_t", self.next_t))
            self.stats.update(d.get("stats") or {})
        except (OSError, ValueError, TypeError):
            pass

    def born(self):
        return [t for t in self.s.towns if t.get("born") and not t.get("destroyed")]

    # ================================================================== time
    def step(self, dt):
        if not self.enabled:
            return
        self.t += dt
        if self.t < 9.0:
            return
        self.t = 0.0
        now = self.s.clock.t
        for t in self.born():
            try:
                self._tend(t, now)
            except Exception:
                errors.report("tending a young village", who=t.get("name"))
        if now >= self.next_t and 7.0 <= self.s.clock.hour <= 14.0:
            self.next_t = now + 0.4 * DAY
            if len(self.born()) < 2 + self.s.wm.size // 1024 and not any(ex.get("kind") == "settle" for ex in self.s.explorers.exps.values()):
                try:
                    if self.send() is not None:
                        self.next_t = now + DAY * self.rng.uniform(3.0, 6.5)
                except Exception:
                    errors.report("sending settlers out")

    # ================================================================== who goes, and where
    def wish(self, t):
        """How much a town wants to send people out: too few beds, restless folk, word of good ground."""
        mgr = self.s.npcs
        folk = [mgr.index[n] for n in mgr.by_town.get(t["id"], ()) if n in mgr.index and mgr.index[n].get("alive")]
        grown = [q for q in folk if 18 <= q.get("age", 0) <= 55]
        if len(grown) < 9 or t.get("hidden") or t.get("destroyed") or t.get("born") and len(grown) < 24:
            return 0.0
        homeless = sum(1 for q in grown if not q.get("home"))
        idle = sum(1 for q in grown if not q.get("job"))
        g = self.s.explorers.guilds.get(t["id"]) or {}
        word = sum(1 for k in g.get("known") or () if str(k).startswith("res:"))
        restless = sum(max(0.0, (q.get("tags") or {}).get("adventurous", 0.0)) for q in grown) / len(grown)
        st = self.s.townreg.state.get(t["id"]) or {}
        return homeless * 0.5 + idle * 0.12 + min(3, word) * 0.7 + restless * 2.0 + len(grown) * 0.02 + float(st.get("unrest", 0.0)) * 2.0

    def _ground(self, land, x, z, culture):
        """What there is to be said for settling at a point: points, or None (nobody would)."""
        from ..world.worldmap import BIOMES
        wm = self.s.wm
        if not land.inside(x, z, 90):
            return None
        for o in self.s.towns:
            if math.hypot(o["x"] - x, o["z"] - z) < FROM + o.get("r", 40) * 0.6:
                return None
        if any(math.hypot(p["x"] - x, p["z"] - z) < 70 for p in (getattr(wm, "pois", None) or ())):
            return None
        H = getattr(self.s, "hollow", None)
        if H is not None:
            from ..hollow import hooks as HK
            if HK.hive_near(H, (x, 60.0, z), 130.0):
                return None                                               # (nobody settles in sight of one of those)
        b = BIOMES[wm.column(int(x), int(z))[1]]
        if b in NEVER or b == "wasteland" and culture != "ashen":
            return None
        pts = [land(x + dx, z + dz) for dx in range(-32, 33, 16) for dz in range(-32, 33, 16)]
        wet = sum(1 for _h, w in pts if w) / float(len(pts))
        hs = sorted(h for h, w in pts if not w)
        if wet > 0.2 or len(hs) < 12:
            return None
        fall = hs[int(len(hs) * 0.9)] - hs[int(len(hs) * 0.1)]
        if fall > 15:
            return None
        near = sum(1 for a in range(8) if land(x + math.cos(a * 0.785) * 58, z + math.sin(a * 0.785) * 58)[1])
        return 1.4 - fall * 0.07 - wet * 2.0 + min(3, near) * 0.12 + (0.5 if b in LIKES.get(culture, ()) else 0.0)

    def site_for(self, t):
        """Where the people of a town would settle: {"x", "z", "why", "key"} or None."""
        land = G.Land(self.s.wm)
        rng = random.Random(hash64(self.s.seed, "settle", t["id"], int(self.s.clock.t // DAY)))
        g = self.s.explorers.guilds.get(t["id"]) or {}
        cands = []
        for key, d in (g.get("known") or {}).items():
            if str(key).startswith("res:") and math.hypot(d["x"] - t["x"], d["z"] - t["z"]) < REACH:
                cands.append((d["x"], d["z"], 0.6, "near %s its explorers found" % d.get("name", "good ground")))
        for k in range(220):                                              # (most of it is somebody's, or water: looked at no farther)
            a, r = rng.random() * math.tau, rng.uniform(FROM + 20, REACH * 0.95)
            cands.append((t["x"] + math.cos(a) * r, t["z"] + math.sin(a) * r, 0.0, None))
        best = None
        for x, z, plus, why in cands:
            for ox, oz in ((0, 0),) if why is None else ((0, 0), (48, 0), (-48, 0), (0, 48), (0, -48)):
                p = self._ground(land, int(x + ox), int(z + oz), t.get("culture"))
                if p is None:
                    continue
                d = math.hypot(x + ox - t["x"], z + oz - t["z"])
                p += plus - d / 1400.0 + rng.random() * 0.1
                if best is None or p > best[0]:
                    best = (p, int(x + ox), int(z + oz), why)
        if best is None:
            return None
        _p, x, z, why = best
        return {"x": x, "z": z, "why": why or "level ground, and nobody on it", "key": "settle:%s:%d,%d" % (t["id"], x, z)}

    def party(self, t, want=6):
        """Who goes: people without a bed or a trade to leave, the restless, couples together, somebody who can build."""
        X, idx = self.s.explorers, self.s.npcs.index
        pool = []
        for nid in self.s.npcs.by_town.get(t["id"], ()):
            q = idx.get(nid)
            if not q or not 18 <= q.get("age", 0) <= 52 or not X._free(nid) or nid in self.s.npcs.active and math.dist(self.s.npcs.active[nid].pos, self.s.player.pos) < 12.0:
                continue
            tg = q.get("tags") or {}
            p = (0.8 if not q.get("home") else 0.0) + (0.4 if not q.get("job") else 0.0) + tg.get("adventurous", 0) * 0.8 + tg.get("community", 0) * 0.3 + tg.get("hardworking", 0) * 0.3 + q.get("courage", 0.5) * 0.3 \
                - (0.6 if q.get("role") else 0.0) - (0.3 if q.get("age", 0) > 42 else 0.0) + self.rng.random() * 0.2
            if q.get("prof") in ("builder", "carpenter", "mason", "farmer", "hunter", "laborer"):
                p += 0.35
            pool.append((p, nid))
        pool.sort(reverse=True)
        chosen = []

        def take(nid):
            if nid not in chosen and any(nid == n for _p, n in pool):
                chosen.append(nid)
                sp = idx[nid].get("partner")
                if sp and len(chosen) < want + 1:
                    take(sp)
        hands = next((n for _p, n in pool if idx[n].get("prof") in ("builder", "carpenter", "mason", "laborer")), None)
        if hands:
            take(hands)
        for p, nid in pool:
            if len(chosen) >= want:
                break
            if p > 0.45:
                take(nid)
        return chosen

    def send(self, tid=None, site=None):
        """Settlers set out from the town that most wants to send them (or from the one asked for).  Returns the expedition or None."""
        towns = [t for t in self.s.towns if not t.get("destroyed") and not t.get("hidden") and not self.s.townreg.is_dormant(t["id"])]
        if tid:
            ranked = [t for t in towns if t["id"] == tid]
        else:
            ranked = sorted(((self.wish(t) * (0.8 + 0.4 * self.rng.random()), t["id"], t) for t in towns), reverse=True)
            ranked = [t for w, _i, t in ranked if w > 0.8][:6]
        for t in ranked:
            who = self.party(t)
            if len(who) < 4:
                continue
            at = site or self.site_for(t)
            if at is None:
                continue
            from ..ai import landscape as L
            goal = {"type": "settle", "key": at["key"], "id": None, "name": "new ground to the %s" % L.compass(at["x"] - t["x"], at["z"] - t["z"]), "x": at["x"], "z": at["z"], "y": 64, "why": at["why"],
                    "dist": int(math.hypot(at["x"] - t["x"], at["z"] - t["z"])), "src": "council", "dir": L.compass(at["x"] - t["x"], at["z"] - t["z"])}
            idx = self.s.npcs.index
            lead = max(who, key=lambda n: (idx[n].get("tags") or {}).get("adventurous", 0) + idx[n].get("courage", 0.5) + (0.5 if idx[n].get("calling") == "explorer" else 0.0))
            ex = self.s.explorers.launch(t["id"], goal=goal, leader=lead, members=[n for n in who if n != lead], kind="settle")
            if ex is None:
                continue
            self.stats["sent"] += 1
            st = self.s.townreg.state.get(t["id"]) or {}
            packs = {}
            for res, share, cap in (("wood", 0.2, 220.0), ("stone", 0.2, 200.0), ("food", 0.2, 120.0), ("cloth", 0.15, 40.0), ("goods", 0.12, 60.0), ("ore", 0.1, 30.0)):
                v = min(cap, float((st.get("stock") or {}).get(res, 0.0)) * share)
                st["stock"][res] = st["stock"].get(res, 0.0) - v
                packs[res] = round(v, 1)
            ex["packs"] = packs
            self.s.director.post("%d people of %s have set out to settle %s." % (len(ex["members"]), t["name"], goal["name"].replace("new ground", "the empty ground")), "settlers", t["id"])
            self.s.hist.log(self.s.clock.year, "settlers", "%s of %s led %d people out to look for new ground." % (self.s.explorers.name_of(lead), t["name"], len(ex["members"])), towns=[t["id"]], persons=[], imp=2)
            return ex
        return None

    # ================================================================== the day it begins
    def arrived(self, ex):
        """The settlers are where they were going (sim/explorers.py _arrive).  True: there is a village there now, and they live in it."""
        if ex["kind"] == "join":
            return self._joined(ex)
        try:
            t = self.found(ex)
        except Exception:
            errors.report("founding a village", who=ex.get("id"))
            t = None
        return t is not None

    def _level_spot(self, land, x, z):
        """The levellest dry ground near a point for a camp and a green: (x, z, y)."""
        best = None
        for r in range(0, 45, 5):
            for k in range(max(1, r)):
                a = math.tau * k / max(1, r)
                cx, cz = int(x + math.cos(a) * r), int(z + math.sin(a) * r)
                pts = [land(cx + dx, cz + dz) for dx in (-9, 0, 9) for dz in (-24, -14, -6, 0, 6)]
                if any(w for _h, w in pts) or not land.inside(cx, cz, 60):
                    continue
                hs = sorted(h for h, _w in pts)
                sc = (hs[-1] - hs[0]) + r * 0.06
                if best is None or sc < best[0]:
                    best = (sc, cx, cz, hs[len(hs) // 2])
        return best[1:] if best else None

    def found(self, ex, name=None):
        """A village where there was none.  Returns its record, or None (no ground after all: they turn back)."""
        s, reg, mgr = self.s, self.s.townreg, self.s.npcs
        mother = s.town_by_id.get(ex["town"])
        land = G.Land(s.wm)
        spot = self._level_spot(land, ex["goal"]["x"], ex["goal"]["z"])
        if mother is None or spot is None or any(math.hypot(o["x"] - spot[0], o["z"] - spot[1]) < 150 for o in s.towns):
            self.stats["lost"] += 1
            return None
        x, z, y = spot
        n = max([int(t["id"][1:]) for t in s.towns if str(t["id"])[1:].isdigit()] or [0]) + 1
        tid = "t%d" % n
        rng = random.Random(hash64(s.seed, "born", tid))
        t = {k: copy.deepcopy(v) for k, v in mother.items() if k not in ("lie", "seat", "site", "gates", "rumors", "capital", "leader", "goods", "trade", "events", "notables", "androids", "keep_water", "remote", "as_made",
                                                                          "era_note", "river", "coast", "seaside", "lake", "precursor", "refounded", "born", "metro")}
        leader = mgr.index.get(ex["leader"]) or {}
        last = (leader.get("name") or "").split(" ")[-1]
        t.update({"id": tid, "x": x, "z": z, "h": y, "r": 40, "type": "camp", "name": name or self._name(rng, mother, leader), "founded": s.clock.year, "born": s.clock.year, "age": 0, "mother": mother["id"], "gen": 4,
                  "biome": s.wm.biome_name_at(x, z) if hasattr(s.wm, "biome_name_at") else mother.get("biome"), "wealth": round(clamp(float(mother.get("wealth", 0.4)) * 0.6, 0.12, 0.5), 3),
                  "tech": round(min(float(reg.tech_of(mother)), 0.95) * 0.92, 4), "pop": float(len(ex["members"])), "sim_npcs": len(ex["members"]), "destroyed": False, "hidden": False, "site": None, "gates": [], "rumors": [],
                  "events": [], "notables": [], "unrest": 0.0, "fame": 0.0, "androids": 0.0, "families": [last] if last else list(mother.get("families") or ["Smith"])[:1], "founder": leader.get("name")})
        s.towns.append(t)
        s.town_by_id[tid] = t
        reg.__dict__.pop("_town_grid", None)
        civ = s.hist.civ(t.get("civ")) if hasattr(s.hist, "civ") else None
        if civ is not None and isinstance(civ.get("towns"), list) and tid not in civ["towns"]:
            civ["towns"].append(tid)
        st = reg.state[tid] = reg._new_state(t)
        st["stock"] = {k: round(float((ex.get("packs") or {}).get(k, 0.0)) + (30.0 if k in ("wood", "stone", "food") else 4.0), 1) for k in st["stock"]}
        st["treasury"] = 120.0 + 30.0 * len(ex["members"])
        st["dev"], st["born"] = 90.0, round(s.clock.t, 1)
        reg.buildings[tid] = []
        st["overrides"]["@town"] = {"record": {k: v for k, v in t.items() if k not in ("events", "families")}}       # (so that the chunk generator's processes know of it: terrain4.towns)
        s.world.town_overrides[tid] = st["overrides"]
        self._camp(t, st, x, z, y, rng)
        self._green(t, st, x, z, y, rng)
        # they are people of this place now
        for nid in list(ex["members"]):
            self.move(nid, tid)
        self._beds(t)
        X = s.explorers
        g = X._guild(tid)
        g["members"] = [nid for nid in ex["members"] if (mgr.index.get(nid) or {}).get("calling") == "explorer"][:3]
        for nid in g["members"]:
            old = X.guilds.get(mother["id"])
            if old and nid in old["members"]:
                old["members"].remove(nid)
        g["known"] = dict((X.guilds.get(mother["id"]) or {}).get("known") or {})
        s.hist.log(s.clock.year, "founding", "%s was founded by %d settlers from %s, led by %s: %s." % (t["name"], len(ex["members"]), mother["name"], leader.get("name", "one of them"), ex["goal"].get("why", "good ground")),
                   [t["civ"]] if t.get("civ") else [], [tid, mother["id"]], imp=3)
        s.director.post("Settlers from %s have founded a village: %s, %d paces to the %s." % (mother["name"], t["name"], int(math.hypot(x - mother["x"], z - mother["z"])), ex["goal"].get("dir") or "far country"), "settlers", tid)
        s.__dict__.pop("_map_png", None)
        s.app.broadcast({"t": "map_dirty"})
        routes = getattr(s.hist, "trade_routes", None)
        if routes is not None:
            routes.append({"a": mother["id"], "b": tid, "civs": [mother.get("civ"), t.get("civ")], "kind": "daughter", "goods_ab": ["tools", "cloth"], "goods_ba": ["timber", "grain"],
                           "dist": int(math.hypot(x - mother["x"], z - mother["z"])), "opened": s.clock.year})
            mother.setdefault("trade", []).append(tid)
            t["trade"] = [mother["id"]]
        X.plan_road(mother["id"], {"key": "town:" + tid, "kind": "town", "id": tid, "name": t["name"], "x": x, "z": z})
        s.roadworks.want_lots(t, st)
        self.stats["founded"] += 1
        for nid in ex["members"]:
            a = mgr.active.get(nid)
            if a is not None:
                a.mind.feel("hope", 0.5, None, "we've come to where we're going to live", None, s.clock.t)
                a.mind.remember(s.clock.t, "founding", "we founded %s" % t["name"], ex["leader"] if nid != ex["leader"] else None, [x, y, z], 0.8, 0.95, tags=["founding", "home"])
        return t

    def _name(self, rng, mother, leader):
        from ..world import names as NM
        used = {t.get("name") for t in self.s.towns}
        cul = mother.get("culture") or "hearth"
        who = {"first": leader.get("first"), "last": (leader.get("name") or "").split(" ")[-1]}
        for k in range(14):
            v = (NM.founder_place(rng, cul, who) if k % 3 == 0 else NM.sister_place(rng, cul, mother.get("name")) if k % 3 == 1 else NM.place_name(rng, cul)) or NM.place_name(rng, cul)
            if v and v not in used:
                return v
        return "New " + mother.get("name", "Ground")

    def _camp(self, t, st, x, z, y, rng):
        """Tents round a fire, north of what will be the green - up within the hour, while there is light."""
        reg, tid = self.s.townreg, t["id"]
        w, d = 17, 17
        x0, z0 = x - w // 2, z - 6 - d
        cy = sorted(G.Land(self.s.wm)(x0 + a, z0 + c)[0] for a in (0, 8, 16) for c in (0, 8, 16))[4]
        cy = int(clamp(cy, y - 1, y + 1))
        e = {"key": "%s:0" % tid, "kind": "camp", "store": None, "label": "Camp", "name": "%s camp" % t["name"], "district": "residential", "quarter": "residential", "tier": 0, "rot": 2, "x0": x0, "z0": z0, "x1": x0 + w - 1,
             "z1": z0 + d - 1, "y": cy, "owner_family": None, "status": "construction", "owner": None, "residents": [], "anchors": [], "rooms": [], "beauty": 0.2, "value": 20.0, "new": True}
        reg.add_entry(tid, e)
        spec = {"kind": "camp", "culture": t["culture"], "tier": 0, "tech": t["tech"], "w": w, "d": d, "seed": rng.randint(0, 10 ** 8), "variant": rng.randint(0, 99), "residents": 8, "stations": None, "name": e["name"], "gen": 4}
        if t.get("era") not in (None, "mixed"):
            spec["era"] = t["era"]
        proj = {"key": e["key"], "spec": spec, "progress": 0, "started": self.s.clock.t, "builders": [], "store": None, "kind": "camp", "plan": "camp", "order": "storey", "subst": {}, "wait": None, "ahead": [], "claims": {},
                "plot": {"x0": x0, "z0": z0, "x1": x0 + w - 1, "z1": z0 + d - 1, "rot": 2, "spec": spec, "y": cy}, "y": cy}
        st["projects"].append(proj)
        st["overrides"][e["key"]] = {"new": True, "plot": dict(proj["plot"], progress=0, kind="camp")}
        reg._sync_progress(tid, proj)
        had = dict(st["stock"])
        st["stock"].update({k: 10 ** 6 for k in st["stock"]})              # (they carried it with them)
        try:
            from . import sitework as SW
            for _ in range(500):                                          # (what stands there comes down, where the world is loaded)
                job = SW.next_job(reg, tid, proj, _Hand(x, z), self.s.clock.t)
                if not isinstance(job, dict):
                    break
                SW.do(reg, tid, proj, job, None)
            for _ in range(40):
                if proj not in st["projects"]:
                    break
                reg.advance_project(tid, proj, 600)
            if proj in st["projects"]:                                    # (somebody in the way: the rest of it whenever they step aside)
                proj["cleared"] = True
        finally:
            st["stock"] = had
        return e

    def _green(self, t, st, x, z, y, rng):
        """The middle of the place that is to be: level ground, a well, a board, somewhere to sit."""
        reg, RW = self.s.townreg, self.s.roadworks
        cells = sorted(((x + dx, z + dz) for dx in range(-5, 6) for dz in range(-5, 6) if dx * dx + dz * dz <= 27), key=lambda c: (c[0] - x) ** 2 + (c[1] - z) ** 2)
        var = K.variant(t.get("culture", "hearth"), 1)
        w = {"id": "%s/g" % t["id"], "kind": "green", "name": "the green", "c": [[c[0], c[1], 2 * y, 0] for c in cells], "w": 0, "n": 0.0, "status": "planned", "t": round(self.s.clock.t, 1),
             "mats": [[0, RW._surface(t, min(0.5, t["tech"]), 0)]], "culture": t.get("culture"), "why": "the middle of %s" % t["name"], "spurs": {}, "lots": [], "score": 1.0, "f": [],
             "lamps": [[x, z, y, 0, "well_head", K.meta(0, var), len(cells) - 1], [x + 3, z - 3, y, 2, "notice_board", K.meta(2, var), len(cells) - 1], [x - 3, z - 3, y, 1, "bench", K.meta(1, var), len(cells) - 1],
                       [x - 3, z + 3, y, 1, "bench", K.meta(1, var), len(cells) - 1], [x + 4, z + 2, y, 3, "street_light", K.meta(3, var), len(cells) - 1]]}
        st.setdefault("lanes", []).append(w)
        e = {"key": "%s:g" % t["id"], "kind": "plaza", "store": None, "label": "Green", "name": "The green of %s" % t["name"], "district": "civic", "quarter": "civic_square", "tier": 1, "rot": 0, "x0": x - 5, "z0": z - 5, "x1": x + 5,
             "z1": z + 5, "y": y, "owner_family": None, "status": "built", "owner": None, "residents": [], "rooms": [], "beauty": 0.4, "value": 0.0, "green": True, "outside": [x, y + 1, z + 5],
             "anchors": [{"k": "gather", "p": [x, y + 1, z + 2], "s": [x, y + 1, z + 2]}, {"k": "water_source", "p": [x, y + 1, z], "s": [x, y + 1, z + 1]}, {"k": "seat", "p": [x - 3, y + 1, z - 3], "s": [x - 2, y + 1, z - 3], "f": 1, "open_air": True},
                         {"k": "seat", "p": [x - 3, y + 1, z + 3], "s": [x - 2, y + 1, z + 3], "f": 1, "open_air": True}]}
        reg.add_entry(t["id"], e)
        RW.touched()
        return w

    # ================================================================== people
    def move(self, nid, tid):
        """Somebody goes to live in another town: the bed, the bench and the counter they had are free."""
        mgr, reg = self.s.npcs, self.s.townreg
        sm = mgr.index.get(nid)
        if sm is None:
            return False
        old = sm.get("town")
        for e in reg.buildings.get(old, ()):
            if nid in e.get("residents", ()):
                e["residents"].remove(nid)
            if e.get("owner") == nid:
                e["owner"] = None
            for a in e.get("anchors", ()):
                if a.get("owner") == nid:
                    a["owner"] = None
        for lst in (mgr.by_town.get(old) or (),):
            if nid in lst:
                lst.remove(nid)
        to = mgr.by_town.setdefault(tid, [])
        if nid not in to:
            to.append(nid)
        n = mgr.active.get(nid)
        rec = n.d if n is not None else mgr.load_record(nid)
        if rec is None:
            return False
        rec["town"], rec["home"], rec["job"] = tid, None, None
        rec.setdefault("lived", []).append(old)
        sm.update({"town": tid, "home": None, "job": None})
        if n is None:
            t = self.s.town_by_id[tid]
            sm["loc"] = {"kind": "home", "key": None}
            sm["pos"], sm["pos_valid"] = [t["x"] + 0.5, float(t["h"] + 1), t["z"] + 3.5], False
            rec["loc"] = sm["loc"]
            mgr._write(rec)
        return True

    def _house(self, nid, e, a):
        mgr = self.s.npcs
        n = mgr.active.get(nid)
        rec = n.d if n is not None else mgr.load_record(nid)
        if rec is None:
            return
        old = (rec.get("home") or {}).get("key")
        oe = self.s.townreg.by_key.get(old) if old else None
        if oe is not None and nid in oe.get("residents", ()):
            oe["residents"].remove(nid)
        rec["home"] = {"key": e["key"], "bed": a["p"], "stand": a.get("s")}
        mgr.index[nid]["home"] = e["key"]
        if nid not in e["residents"]:
            e["residents"].append(nid)
        if n is None:
            mgr._write(rec)

    def _beds(self, t):
        """Whoever has no bed gets one, a house before a tent, families together.  Returns (free beds in houses, how many sleep in tents)."""
        reg, mgr = self.s.townreg, self.s.npcs
        folk = [nid for nid in mgr.by_town.get(t["id"], ()) if (mgr.index.get(nid) or {}).get("alive")]
        used = {}
        for nid in folk:
            rec = mgr.active[nid].d if nid in mgr.active else None
            h = mgr.index[nid].get("home")
            if h:
                bed = ((rec or mgr.load_record(nid) or {}).get("home") or {}).get("bed")
                used.setdefault(h, []).append((nid, tuple(bed) if bed else None))
        free, tents = [], []
        for e in reg.buildings.get(t["id"], ()):
            if e.get("status") != "built" or e.get("kind") == "plaza" or e.get("store") in ("inn", "hotel"):
                continue
            taken = {b for _n, b in used.get(e["key"], ())}
            for a in e.get("anchors", ()):
                if a["k"] == "bed" and a.get("slot", 0) < 10 and tuple(a["p"]) not in taken:
                    (tents if e["kind"] == "camp" else free).append((e, a))
        in_tents = [nid for e in reg.buildings.get(t["id"], ()) if e.get("kind") == "camp" for nid, _b in used.get(e["key"], ())]
        none = [nid for nid in folk if not mgr.index[nid].get("home")]
        for nid in none + in_tents:
            home = mgr.index[nid].get("home")
            sp = mgr.index.get(mgr.index[nid].get("partner") or "") or {}
            pick = next((q for q in free if q[0]["key"] == sp.get("home") and q[0]["kind"] != "camp"), None) or (free[0] if free else None)
            if pick is None and not home:
                pick = tents[0] if tents else None
            if pick is None:
                continue
            (free if pick in free else tents).remove(pick)
            self._house(nid, *pick)
        left = sum(1 for nid in folk if (reg.by_key.get(mgr.index[nid].get("home") or "") or {}).get("kind") == "camp")
        return len(free), left

    # ================================================================== the years after
    def _tend(self, t, now):
        reg, mgr = self.s.townreg, self.s.npcs
        tid = t["id"]
        st = reg.state.get(tid)
        if st is None:
            return
        free, tents = self._beds(t)
        built = [e for e in reg.buildings.get(tid, ()) if e.get("status") == "built" and e.get("kind") not in ("plaza", "camp")]
        folk = [nid for nid in mgr.by_town.get(tid, ()) if (mgr.index.get(nid) or {}).get("alive")]
        t["sim_npcs"] = len(folk)
        t["pop"] = round(len(folk) * 3.2, 1)
        kind = "camp"
        for k, houses, people in GROWS:
            if len(built) >= houses and len(folk) >= people:
                kind = k
        order = [g[0] for g in GROWS]
        if order.index(kind) > order.index(t["type"] if t["type"] in order else "camp"):
            t["type"] = kind
            t["r"] = max(int(t.get("r", 40)), 40)
            self.s.__dict__.pop("_map_png", None)
            self.s.app.broadcast({"t": "map_dirty"})
            if kind != "camp":
                self.s.director.post("%s has grown into a %s." % (t["name"], kind), "settlers", tid)
                self.s.hist.log(self.s.clock.year, "growth", "%s has grown into a %s: %d houses, %d people known by name." % (t["name"], kind, len(built), len(folk)), towns=[tid], imp=2)
        far = [math.hypot((e["x0"] + e["x1"]) / 2.0 - t["x"], (e["z0"] + e["z1"]) / 2.0 - t["z"]) + 12 for e in reg.buildings.get(tid, ()) if e.get("status") in ("built", "construction")]
        if far and max(far) > t["r"] * 1.05:
            t["r"] = int(min(120, max(far)))
            reg.__dict__.pop("_town_grid", None)
        ov = st["overrides"].get("@town")
        if ov:
            ov["record"].update({"r": t["r"], "type": t["type"]})
        # something to eat: they came with what they could carry, and they dig and hunt
        st["stock"]["food"] = st["stock"].get("food", 0.0) + 0.02 * len(folk)
        st["stock"]["wood"] = st["stock"].get("wood", 0.0) + 0.05 * len(folk)
        st["stock"]["stone"] = st["stock"].get("stone", 0.0) + 0.04 * len(folk)
        # their children are sent for
        if free >= 1:
            for nid in list(folk):
                for k in mgr.index[nid].get("kin") or ():
                    q = mgr.index.get(k)
                    if q and q.get("alive") and q.get("age", 99) < 16 and q.get("town") != tid and k not in mgr.active and not q.get("exp") and not q.get("ax") and not q.get("pinned") and q.get("state") != "capsule" \
                            and not any((mgr.index.get(p) or {}).get("town") == q.get("town") and (mgr.index.get(p) or {}).get("age", 0) >= 18 and p != nid for p in q.get("kin") or ()) and free >= 1:
                        self.move(k, tid)
                        free -= 1
        # others hear of it
        if free >= 2 and tents == 0 and now > st.get("join_t", 0.0) and 7.0 <= self.s.clock.hour <= 13.0:
            st["join_t"] = now + DAY * self.rng.uniform(0.5, 1.4)
            self._call(t, free)
        if tents == 0 and len(built) >= 2:
            self._strike(t, st)

    def _call(self, t, free):
        """People of the crowded towns of the same people come to live there: they travel, as anybody has to."""
        X = self.s.explorers
        if sum(1 for ex in X.exps.values() if ex["kind"] == "join") >= 3:
            return None
        towns = [q for q in self.s.towns if q.get("civ") == t.get("civ") and q["id"] != t["id"] and not q.get("destroyed") and not q.get("hidden") and not self.s.townreg.is_dormant(q["id"])
                 and math.hypot(q["x"] - t["x"], q["z"] - t["z"]) < 900]
        towns.sort(key=lambda q: -self.wish(q) + math.hypot(q["x"] - t["x"], q["z"] - t["z"]) / 500.0)
        for q in towns[:3]:
            who = self.party(q, want=2)[:3]
            if not who:
                continue
            goal = {"type": "settle", "key": "join:%s" % t["id"], "id": t["id"], "name": t["name"], "x": t["x"], "z": t["z"] + 4, "y": t["h"], "dist": int(math.hypot(q["x"] - t["x"], q["z"] - t["z"])), "src": "letter", "why": "there are beds there"}
            ex = X.launch(q["id"], goal=goal, leader=who[0], members=who[1:], kind="join")
            if ex is not None:
                return ex
        return None

    def _joined(self, ex):
        t = self.s.town_by_id.get(ex["goal"].get("id"))
        if t is None or t.get("destroyed"):
            return False
        for nid in list(ex["members"]):
            self.move(nid, t["id"])
        self._beds(t)
        self.stats["joined"] += len(ex["members"])
        self.s.director.post("%s %s come to live in %s." % (" and ".join(self.s.explorers.name_of(n) for n in ex["members"][:2]), "have" if len(ex["members"]) > 1 else "has", t["name"]), "settlers", t["id"])
        return True

    def _strike(self, t, st):
        """The last tent is empty: down it comes, and there is a lot where it stood."""
        reg = self.s.townreg
        e = reg.by_key.get("%s:0" % t["id"])
        if e is None or e.get("kind") != "camp" or e.get("status") != "built":
            return
        w = self.s.world
        p = self.s.player.pos
        if e["x0"] - 2 <= p[0] <= e["x1"] + 3 and e["z0"] - 2 <= p[2] <= e["z1"] + 3:
            return                                                       # (not over the player's head)
        ov = st["overrides"].get(e["key"])
        spec = ((ov or {}).get("plot") or {}).get("spec")
        chunks = {(cx, cz) for cx in range(e["x0"] >> 4, (e["x1"] >> 4) + 1) for cz in range(e["z0"] >> 4, (e["z1"] >> 4) + 1)}
        loaded = [c for c in chunks if w.get_chunk(*c) is not None]
        if loaded and len(loaded) < len(chunks):
            return                                                       # (half in the world: when it is all there, or none of it)
        if loaded:
            from ..build.city_engine import plot_blueprint
            from ..build.blueprint import rotate_xz
            bp = plot_blueprint(dict(ov["plot"], spec=spec)) if spec else None
            if bp is not None:
                for (x, yy, z), _b in list(bp.blocks.items()):
                    if yy < 1:
                        continue
                    rx, rz = rotate_xz(x, z, bp.w, bp.d, e["rot"])
                    wx, wy, wz = e["x0"] + rx, e["y"] + yy, e["z0"] + rz
                    if w.get(wx, wy, wz) and not reg._body_in(wx, wy, wz):
                        w.set(wx, wy, wz, 0, 0, ("construction", t["id"]))
        st["overrides"].pop(e["key"], None)
        e.update({"kind": "lot", "status": "lot", "name": None, "label": None, "anchors": [], "rooms": [], "residents": [], "quarter": "high_street", "district": "commercial", "tier": 1, "value": 120.0, "fall": 0.0})
        st["history"].append({"t": self.s.clock.t, "text": "The last of the tents came down"})

    def on_map(self):
        return [{"id": t["id"], "name": t["name"], "born": t["born"]} for t in self.born()]


class _Hand:
    """(whoever does the levelling for a camp: near everything)"""
    id = "settlers"

    def __init__(self, x, z):
        self.pos = [x, 0, z]


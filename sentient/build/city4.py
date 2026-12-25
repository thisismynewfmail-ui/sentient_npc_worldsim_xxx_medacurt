"""CITYBUILDING engine, generation 4 (docs/generation4.md): towns laid on the land.

What a town is made of - its quarters, its stores, its services, its great buildings - is still generation 3's (city3.py).  How it
lies is new:

  * the ground is the surveyed lie of the land (world/lie.py): streets climb and fall with it in half steps, every lot has a level
    of its own, taken from the street before its door; water is left where it runs - avenues cross it on bridges, other streets end
    at the quay;
  * streets divide the town the way towns grow: round a square, four main streets set off from one another like the arms of a mill,
    and between them quarters split again and again into blocks of many sizes (peoples who build by rule keep their grid);
  * in the denser quarters houses stand wall to wall along the street, each told which of its walls it shares ("party"), with a
    passage here and there into the courts behind them; in the garden quarters and the villages they stand in their own ground;
  * pavements and kerbs, lamps of the people's own make, trees, benches, letter boxes, notice boards and handcarts,
    tables before the cafes, wells and fountains; washing, trees and garden beds in the courts;
  * the country roads are led in from where they reach the town to the nearest street.

The plan is a pure function of (seed, town record), as before.  Levels are in half blocks: plan["sy"][(x, z)] = 2 * y, or 2 * y + 1
where a half step lies on the block at y.  A plot's "y" is the level its ground floor is laid at, "pad" the ground levelled for it.
"""
import heapq
import math
import random
from collections import deque

from ..core.rng import hash64, clamp
from ..world import blocks as B, kit as K
from ..world.chunk import H
from ..world.lie import lie_of
from . import city3
from .city3 import TownPlanner3, HOMES, SIZE_OF, MEGASTRUCTURES, MEGA_COST
from .city_engine import TownPlanner, STORES, ERA_NO_STORES, FIELD_CROPS, N_, E_, S_, W_, _street_material
from .structures import catalogue as CAT

GEN4 = 4
b = B.bid
KID = B.KIT_ID
LADDER = b("ladder")
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
# (the short side of a block: two rows of houses back to back; its longest side), width of the main streets, of streets, of lanes, share
# of lanes
PARAMS = {
    "village": ((24, 31, 40), 4, 3, 3, 0.35), "farm": ((28, 36, 44), 4, 3, 3, 0.3), "fishing": ((22, 30, 38), 4, 3, 3, 0.35), "mining": ((22, 30, 38), 4, 3, 3, 0.35),
    "fortress": ((25, 31, 42), 5, 4, 3, 0.4), "monastery": ((24, 31, 38), 4, 3, 3, 0.2), "ruins": ((24, 31, 40), 4, 3, 3, 0.3), "town": ((26, 32, 46), 6, 4, 3, 0.4),
    "industrial": ((28, 36, 50), 7, 5, 4, 0.25), "city": ((27, 33, 50), 8, 5, 3, 0.35), "metropolis": ((29, 35, 56), 11, 6, 4, 0.25),
}
GRID = {"meridian", "aurelian"}                        # peoples who lay their towns out by rule
URBAN = ("town", "city", "metropolis", "industrial", "fortress")
# homes of the streets built wall to wall
HOMES_DENSE = {
    "slum": [("tenement", 4), ("hovel_row", 3), ("shack", 1), ("ashen_shelter", 1), ("rowhouse", 1)],
    "workers_quarter": [("rowhouse", 4), ("tenement", 4), ("townhouse", 2), ("dormitory_house", 1), ("apartment_block", 2)],
    "residential": [("townhouse", 6), ("rowhouse", 3), ("split_house", 1), ("apartment_block", 2), ("family_house", 2), ("tenement", 1), ("neo_machiya_shop", 1)],
    "garden_suburb": [("townhouse", 5), ("terrace_villa", 3), ("split_house", 2), ("family_house", 1)],
    "villa_quarter": [("townhouse", 4), ("terrace_villa", 3), ("villa", 1)],
}
# how much of the ground left for ordinary lots is kept for homes, whatever trades a town would like to have
HOME_SHARE = {"village": 0.46, "farm": 0.5, "fishing": 0.46, "mining": 0.42, "fortress": 0.42, "town": 0.5, "industrial": 0.44, "city": 0.52, "metropolis": 0.54}
# great works that want more ground than a block: (width, depth) with their forecourt, smallest and what a metropolis gives them
GROUND = {"stadium": ((52, 50), (68, 66)), "castle": ((46, 44), (58, 56)), "biodome": ((40, 40), (56, 56))}
# the great works (arch4/great.py): the one each people is known by, what else its cities raise, what they take of a town's blocks,
# and how far from the square they like to stand
GREAT_OWN = {"hearth": "great_cathedral", "iron": "great_station", "sun": "great_ziggurat", "frost": "great_gate", "verdant": "great_tree", "aurelian": "great_basilica", "meridian": "great_tower",
             "ashen": "great_wreck", "stone": "great_gate", "neo": "great_twins", "elder": "great_spire"}
SEAT = (105, 95)                    # the ground of the great works of a metropolis: along its front, and from there to its back
GREAT_COST = {"great_tower": 1, "great_twins": 2, "great_spire": 1, "great_basilica": 2, "great_cathedral": 2, "great_station": 2, "great_ziggurat": 3, "great_tree": 2, "great_gate": 2, "great_wreck": 2,
              "great_colossus": 1, "great_works": 3, "great_reclaim": 1, "grand_reclaim": 2}
GREAT_AT = {"great_tower": 0.3, "great_twins": 0.3, "great_spire": 0.35, "great_basilica": 0.25, "great_cathedral": 0.25, "great_station": 0.5, "great_ziggurat": 0.3, "great_tree": 0.35, "great_gate": 0.55,
            "great_wreck": 0.55, "great_colossus": 0.2, "great_works": 0.9, "great_reclaim": 0.8, "grand_reclaim": 0.7}
for _k in GREAT_COST:
    _a = CAT.ARCHETYPES[_k]
    GROUND[_k] = ((_a.min_size[0] + 2, _a.min_size[1] + 3), (_a.size[0][1] + 4, _a.size[1][1] + 6))


def seat_of(town, seed):
    """(where the great works of a metropolis would go if the ground were level there: (x0, z0, x1, z1) or None;  is it level enough as it is)"""
    a = TownPlanner4(town, seed)
    if not a._grand_here():
        return None, False
    a._plan_grid()
    if a._seat and not a._no_grand:
        return a._seat, True
    b_ = TownPlanner4(town, seed)
    b_._seek = "grand_reclaim"
    b_._plan_grid()
    return b_._seat, False


def make_room(wm, towns, seed):
    """When a world is made: a metropolis digs itself a bench for its works (lie.bench), and only then are the roads laid to it.  However it lies, one wants a hundred
    paces by ninety, dead level."""
    from ..world.lie import bench, drained
    for t in towns:
        if t["type"] != "metropolis" or int(t.get("rev") or 0) < 2 or not t.get("androids") or not t.get("lie") or t.get("destroyed"):
            continue
        st = wm.sites[t["site"]]
        if int(t["rev"]) >= 3:                               # (every one of them: its ground is chosen before a street is laid, and the town goes round it)
            seat, wet = TownPlanner4(t, seed).find_seat()
            if seat is not None:
                lie = bench(t["lie"], seat, t["h"], int(round(t["x"])), int(round(t["z"])), t["r"])
                if wet:                                      # (no dry ground so large anywhere: then it is made, worldmap4.column)
                    st["fill"] = [seat[0] - 4, seat[1] - 4, seat[2] + 4, seat[3] + 4]
                    lie = drained(lie, st["fill"])
                t["lie"], t["seat"] = lie, list(seat)
                st["lie"] = lie
                wm._lies = {}
            else:                                            # (what has no room for them is no metropolis: worldmap4.make_space sees to it that this does not happen)
                t["type"] = "city"
            continue
        for _ in range(4):
            seat, ok = seat_of(t, seed)
            if ok or seat is None:
                break
            t["lie"] = st["lie"] = bench(t["lie"], seat, t["h"], int(round(t["x"])), int(round(t["z"])), t["r"])
        wm._lies = {}


def side_of(rot, world):
    """Which side of a blueprint (its own compass) lies toward a side of the world once it is turned by rot."""
    return (world - rot) & 3


class TownPlanner4(TownPlanner3):
    MEGAS = tuple(GREAT_COST) + MEGASTRUCTURES
    MEGA_COST = dict(MEGA_COST, **GREAT_COST)
    MEGA_SHARE = 3
    SUPER = dict(TownPlanner3.SUPER, **GREAT_AT)

    def _megas(self, blocks):
        """Generation 3's great buildings, and before them the great works: the one its people is known by in every capital and city, a
        figure over some of the towns, several over a metropolis - and the works, where androids are made."""
        big, special = self._open_places(*super()._megas(blocks))
        t, cap, tech = self.type, bool(self.t.get("capital")), self.tech
        if self.ruined and t != "metropolis" or t in ("ruins", "camp", "hamlet", "farm", "fishing", "mining", "village", "monastery"):
            return big, special
        r = random.Random(hash64(self.seed, "great", self.t["id"]))
        old = self.era in ("ancient", "medieval")
        ok = [a.id for a in self.cat.values() if "great" in a.tags and a.id != "grand_reclaim" and a.in_tech(tech) and not (old and a.id in ("great_tower", "great_twins", "great_station", "great_works"))]
        own = GREAT_OWN.get(self.culture)
        want = []
        if t in ("city", "metropolis") or cap:
            want.append(own if own in ok else "great_colossus")
        rest = [k for k in ok if k not in want and k not in ("great_works", "great_reclaim")]
        r.shuffle(rest)
        if "great_colossus" in rest and r.random() < 0.55:                 # (not one in every city of the land)
            rest.remove("great_colossus")
        want += rest[:{"metropolis": 3, "city": 1}.get(t, 0) + (1 if cap and t in ("city", "metropolis") else 0)]
        if t in ("town", "fortress", "industrial") and not cap and r.random() < 0.2:
            want.append("great_colossus" if "great_colossus" in ok else rest[0] if rest else own)
        if self.t.get("androids") and "great_works" in ok and (t == "metropolis" or t in ("city", "industrial") and r.random() < 0.55):
            want.insert(min(1, len(want)), "great_works")
            big = [q for q in big if q[0] != "android_factory"]
        if self.seat:
            want.insert(0, "grand_reclaim")
            big = [q for q in big if q[0] != "android_recycler"]
        elif int(self.t.get("rev") or 0) >= 1 and self.t.get("androids") and "great_reclaim" in ok and t in ("city", "metropolis", "industrial"):       # (a city that has them has somewhere to be rid of them)
            want.insert(min(1, len(want)), "grand_reclaim" if self._grand_here() else "great_reclaim")
            big = [q for q in big if q[0] != "android_recycler"]
        if self.seat and 0 < len(blocks) < 10:               # (little land: then houses before anything else that is great)
            want = ["grand_reclaim"]
        pref = {"grand_reclaim": "industrial", "great_station": "commercial", "great_works": "industrial", "great_reclaim": "industrial", "great_tower": "financial", "great_twins": "financial"}
        return [(k, pref.get(k, "civic"), {}) for k in want if k in ok or k in ("great_colossus", "grand_reclaim") and k in self.cat] + big, special

    def _grand_here(self):
        """A metropolis has one three times the size of what a city has (reclaim2.py) - in worlds from when there was one, and where there is the
        ground for it (_plan_grid, _superblocks: they say so in _no_grand)."""
        a = self.cat.get("grand_reclaim")
        return int(self.t.get("rev") or 0) >= 2 and self.type == self.lay == "metropolis" and a is not None and a.in_tech(self.tech) and not self._no_grand

    _has_grand = False

    def _superblocks(self, blocks, big, center, small_town):
        """(... and for the works of a metropolis six of them: two by three, round no main street)"""
        if self.seat:
            mine = [bl for bl in blocks if bl.get("seat")]
            self._has_grand = bool(mine)
            return mine + super()._superblocks(blocks, [q for q in big if q[0] != "grand_reclaim"], center, small_town) if self._xl else [bl for bl in blocks if bl.get("reserved_for")]
        if not self._xl:
            return [bl for bl in blocks if bl.get("reserved_for")]                    # (their ground was cut out of the quarters as they were split: _split)
        got = self._six(blocks, center, small_town) if any(q[0] == "grand_reclaim" for q in big) else None
        if got is None:
            for i, q in enumerate(big):
                if q[0] == "grand_reclaim":
                    big[i], self._no_grand = ("great_reclaim",) + tuple(q[1:]), True
        out = super()._superblocks(blocks, [q for q in big if q[0] != "grand_reclaim"], center, small_town)
        self._has_grand = got is not None
        return ([got] if got else []) + out

    def _dry_part(self, x0, z0, x1, z1, a):
        """The driest corner of some blocks that is large enough, or None."""
        for w, d in ((a.min_size[0] + 3, a.min_size[1] + 5), (a.min_size[1] + 5, a.min_size[0] + 3)):
            for px in (x0, x1 - w + 1, (x0 + x1 - w) // 2):
                for pz in (z0, z1 - d + 1, (z0 + z1 - d) // 2):
                    if px >= x0 and pz >= z0 and px + w - 1 <= x1 and pz + d - 1 <= z1 and (px in (x0, x1 - w + 1) or pz in (z0, z1 - d + 1)) and self.lie.dry(px, pz, px + w - 1, pz + d - 1):
                        return px, pz, px + w - 1, pz + d - 1
        return None

    def _six(self, blocks, center, small_town):
        a, xl, zl = CAT.ARCHETYPES["grand_reclaim"], self._xl, self._zl
        idx = {(bl["i"], bl["j"]): bl for bl in blocks if not bl.get("mega") and not bl.get("reserved_for") and (bl is not center or small_town)}
        best = None
        for (i, j) in sorted(idx):
            for ni, nj in ((2, 2), (2, 3), (3, 2), (3, 3)):
                g = [(i + p, j + q) for p in range(ni) for q in range(nj)]
                if any(k not in idx for k in g) or any(xl[i + p][2] >= 3 for p in range(1, ni)) or any(zl[j + q][2] >= 3 for q in range(1, nj)):
                    continue
                mem = [idx[k] for k in g]
                x0, z0, x1, z1 = min(m["x0"] for m in mem), min(m["z0"] for m in mem), max(m["x1"] for m in mem), max(m["z1"] for m in mem)
                bw, bd = x1 - x0 + 1, z1 - z0 + 1
                if not (bw - 2 >= a.min_size[0] and bd - 3 >= a.min_size[1] or bd - 2 >= a.min_size[0] and bw - 3 >= a.min_size[1]):
                    continue
                far = max(math.hypot(px - self.cx, pz - self.cz) for px in (x0, x1) for pz in (z0, z1)) / float(self.R)
                if far > 1.12:
                    continue
                if not self.lie.dry(x0, z0, x1, z1):                                        # (a corner of it lies in the river: what is left may still do)
                    sub = self._dry_part(x0, z0, x1, z1, a)
                    if sub is None:
                        continue
                    (x0, z0, x1, z1), bw, bd = sub, sub[2] - sub[0] + 1, sub[3] - sub[1] + 1
                if self.lie.fall(x0, z0, x1, z1) > 9.0 and not self._seek:
                    continue
                dd = math.hypot((x0 + x1) / 2.0 - self.cx, (z0 + z1) / 2.0 - self.cz) / float(self.R)
                sc = len(g) * 0.6 + abs(dd - GREAT_AT["grand_reclaim"]) * 2.0 - sum(0.4 for m in mem if m.get("district") == "industrial") + bw * bd * 1e-5
                if best is None or sc < best[0]:
                    best = (sc, mem, (x0, z0, x1, z1), dd)
        if best is None:
            return None
        _, mem, (x0, z0, x1, z1), dd = best
        self._seat = (x0, z0, x1, z1)
        for x in range(x0, x1 + 1):                                                        # (the streets between them are closed)
            for z in range(z0, z1 + 1):
                if self.occ.get((x, z)) == "street":
                    self.streets.pop((x, z), None)
                    self.street_level.pop((x, z), None)
                    self.occ.pop((x, z), None)
        ends = {"i": [m["i"] for m in mem], "j": [m["j"] for m in mem]}
        nb = dict(mem[0], x0=x0, z0=z0, x1=x1, z1=z1, d=dd, super=[m["id"] for m in mem], reserved_for="grand_reclaim", tier=max(m.get("tier", 1) for m in mem), district="industrial",
                  lines=(xl[min(ends["i"])], xl[max(ends["i"]) + 1], zl[min(ends["j"])], zl[max(ends["j"]) + 1]))
        for m in mem:
            blocks.remove(m)
        blocks.append(nb)
        ids = {m["id"] for m in mem[1:]}
        self.districts = [q for q in self.districts if q["id"] not in ids]
        for q in self.districts:
            if q["id"] == nb["id"]:
                q.update({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "type": "industrial", "tier": nb["tier"]})
        return nb

    def _open_places(self, big, special):
        """What every town has besides houses (arch4/places.py): somewhere to bury people, a garden, a mill where there is grain - and
        a park of its own in a city."""
        t = self.type
        if self.ruined or t in ("camp", "ruins", "hamlet"):
            return big, special
        r = random.Random(hash64(self.seed, "openplaces", self.t["id"]))
        have = {q[0] for q in special}
        if "graveyard" not in have and t != "monastery":
            special.append(("graveyard", "outskirts", {}))
        if "windmill" not in have and t in ("village", "farm", "town", "fishing") and r.random() < {"farm": 1.0, "village": 0.7}.get(t, 0.5):
            special.append(("windmill", "outskirts", {}))
        if "garden" not in have and t in ("village", "farm", "fishing", "town", "city", "metropolis", "fortress", "industrial") and r.random() < (0.6 if self.size < 2 else 0.9):
            special.append(("garden", "rich", {}))
        if t in ("city", "metropolis"):
            big.insert(next((i for i, q in enumerate(big) if q[0] == "market_hall"), len(big) - 1) + 1, ("garden", "residential", {}))
        return big, special
    def __init__(self, town, seed):
        super().__init__(town, seed)
        self.rng = random.Random(hash64(seed, "townplan4", town["id"]))
        self.arch_rng = random.Random(hash64(seed, "townarch4", town["id"]))
        self.lie = lie_of(town)
        self.R = max(16, int(town.get("r", 40) * 0.9))
        # a town hemmed in by its neighbours is laid out as the smaller place it has the room for
        self.lay = self.type
        for kind, room, less in (("metropolis", 132, "city"), ("city", 98, "town"), ("industrial", 76, "mining"), ("fortress", 54, "village"), ("town", 66, "village")):
            if self.lay == kind and town.get("r", 40) < room:
                self.lay = less
        self.size = min(self.size, SIZE_OF.get(self.lay, 1))
        self.y = self.lie.y(self.cx, self.cz)
        self.sy = {}
        self.bridge = set()
        self.yard = {}
        self.keep = set()
        self._on = ({}, {})                 # the street a cell lies on along x and along z: the two edges of it
        self._lots = []
        self._packed = False
        self._no_grand = False
        self.seat = tuple(town["seat"]) if town.get("seat") and self.type == "metropolis" and not self.ruined else None      # (the ground of its works: make_room)
        if self.seat:
            self.MEGA_COST = dict(self.MEGA_COST, grand_reclaim=0)        # (whatever else it can afford)
        self._seek = self._seat = None       # (looking for where the great works would go, however steep it is: seat_of)
        self._xl = self._zl = None
        self._want = []
        self._left = []
        self.cat = {a.id: a for a in CAT.catalogue_for(self.culture, era=self.era, gen=4)}

    # ================================================================== the plan
    def plan(self):
        if self.type == "camp":
            self._plan_camp()
        elif self.type == "hamlet":
            self._plan_lane()
        else:
            self._plan_grid()
        self._roads_in()
        self._approaches()
        self._levels()
        self._stand_plots()
        self._party()
        self._dress_streets()
        self._yards()
        self._furnish_streets()
        self._courts()
        self._water()
        for f in self.features:
            f.setdefault("y", self._foot(f["x"], f["z"]))
        self._of_the_age()
        return self.result()

    def _of_the_age(self):
        """In a world of one age, a great building that keeps a shop of another keeps the age's own instead."""
        ban = ERA_NO_STORES.get(self.era) if self.era else None
        if not ban:
            return
        for pl in self.plots:
            sp = pl.get("spec")
            if not sp or pl.get("store") not in ban and sp.get("store_id") not in ban:
                continue
            use = "tavern" if (pl.get("store") or sp.get("store_id")) in ("coffee_shop", "arcade") else "general_store"
            info = STORES[use]
            old = STORES.get(pl.get("store") or sp.get("store_id")) or {"stations": ()}
            pl["store"] = use
            sp["store_id"] = use
            if sp.get("store"):
                sp["store"] = info["label"]
            if sp.get("stations"):
                sp["stations"] = [s for s in sp["stations"] if s not in old["stations"]] + [s for s in info["stations"] if s not in sp["stations"]]

    def result(self):
        res = TownPlanner.result(self)
        res["gen"] = GEN4
        res["sy"] = self.sy
        res["bridge"] = self.bridge
        res["yard"] = self.yard
        qnames = {bl.get("id"): bl.get("qname") for bl in self.blocks or ()}
        for pl in res["plots"]:
            sp = pl.get("spec")
            if sp:
                sp["gen"] = GEN4
                sp["headroom"] = max(12, H - 4 - int(pl.get("y", self.y)))
                # how much ground of its own it has before its door, up to two blocks: a portico stands on that, never in the street
                sp["apron"] = next((k - 1 for k in (1, 2) if any(c in self.streets for c in self._front_cells(pl, k))), 2)
                if self.t.get("androids"):
                    sp["androids"] = self.t["androids"]
                    sp["cold"] = round(min(1.4, max(0.3, 1.45 - float(self.wealth) + (0.3 if self.culture == "ashen" else 0.0))), 2)
            if qnames.get(pl.get("block")):
                pl["qname"] = qnames[pl["block"]]
        return res

    def _foot(self, x, z):
        """The top block of the ground at a cell of the town."""
        s = self.sy.get((x, z))
        return s // 2 if s is not None else self.lie.y(x, z)

    # ================================================================== streets and blocks
    def _paint_street(self, x0, z0, x1, z1, level, axis=None):
        mat = _street_material(self.tech, self.culture, level, self.ruined)
        lim = (self.R + 14 if self.R < 60 else self.R + 10) ** 2
        w, d = abs(x1 - x0) + 1, abs(z1 - z0) + 1
        if axis is None:                                     # (a lane is long; a green belongs to both its streets)
            axis = 2 if min(w, d) * 2 > max(w, d) else 0 if w > d else 1
        edges = ((min(z0, z1), max(z0, z1)), (min(x0, x1), max(x0, x1)))
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for z in range(min(z0, z1), max(z0, z1) + 1):
                if (x - self.cx) ** 2 + (z - self.cz) ** 2 > lim or (level < 2 and self.lie.wet(x, z)):
                    continue
                if level >= self.street_level.get((x, z), -1):
                    self.streets[(x, z)] = mat
                    self.street_level[(x, z)] = level
                self.occ[(x, z)] = "street"
                for ax in ((axis,) if axis < 2 else (0, 1)):
                    had = self._on[ax].get((x, z))
                    if had is None or had[1] - had[0] < edges[ax][1] - edges[ax][0]:
                        self._on[ax][(x, z)] = edges[ax]

    def _split(self, x0, z0, x1, z1, lines, prm, out, depth=0):
        """Split a quarter by streets until its parts are blocks.  lines: the streets round it (west, east, north, south) as
        (first cell, last cell, level)."""
        rng = self.rng
        (bmin, bmax, long_), avenue, street, lane, lanes = prm
        w, d = x1 - x0 + 1, z1 - z0 + 1
        if w < 12 or d < 12:
            return
        # room for a great work: cut its ground out of the corner of the quarter nearest the square, whichever way round it goes in
        for want, (nw, nd) in [(q, s) for q in self._want for s in (q[1], q[1][::-1])]:
            kind = want[0]
            if w >= nw and d >= nd and (w - nw >= bmin * 0.7 or w - nw <= 5) and (d - nd >= bmin * 0.7 or d - nd <= 5):
                near_w, near_n = abs(x0 - self.cx) < abs(x1 - self.cx), abs(z0 - self.cz) < abs(z1 - self.cz)
                px0, pz0 = (x0 if near_w or w - nw <= 5 else x1 - nw + 1), (z0 if near_n or d - nd <= 5 else z1 - nd + 1)
                px1, pz1 = px0 + nw - 1, pz0 + nd - 1
                far = max(math.hypot(px - self.cx, pz - self.cz) for px in (px0, px1) for pz in (pz0, pz1)) / self.R
                if far > 1.06 or not self.lie.dry(px0, pz0, px1, pz1) or self.lie.fall(px0, pz0, px1, pz1) > (9.0 if kind != self._seek else 99.0):
                    continue
                if w - nw > 5:
                    a = (x0 + nw, x0 + nw + street - 1, 1) if near_w else (x1 - nw - street + 1, x1 - nw, 1)
                    self._split(x0, z0, a[0] - 1, z1, (lines[0], a, lines[2], lines[3]), prm, out, depth + 1)
                    self._split(a[1] + 1, z0, x1, z1, (a, lines[1], lines[2], lines[3]), prm, out, depth + 1)
                    return
                if d - nd > 5:
                    a = (z0 + nd, z0 + nd + street - 1, 1) if near_n else (z1 - nd - street + 1, z1 - nd, 1)
                    self._split(x0, z0, x1, a[0] - 1, (lines[0], lines[1], lines[2], a), prm, out, depth + 1)
                    self._split(x0, a[1] + 1, x1, z1, (lines[0], lines[1], a, lines[3]), prm, out, depth + 1)
                    return
                self._want.remove(want)
                self._seat = (x0, z0, x1, z1) if kind == "grand_reclaim" else self._seat
                out.append({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "lines": lines, "reserved_for": kind})
                return
        if min(w, d) <= bmax and max(w, d) <= long_:
            out.append({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "lines": lines})
            return
        cut_x = w >= d if min(w, d) <= bmax or rng.random() < 0.75 else w < d
        if (w if cut_x else d) < 2 * bmin + lane:
            cut_x = not cut_x
        size, other = (w, d) if cut_x else (d, w)
        if size < 2 * 14 + lane:
            out.append({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "lines": lines})
            return
        big = max(w, d) > long_ * 1.9 and self.lay in ("city", "metropolis", "industrial")
        if big:
            sw, lvl = max(street, avenue - 4), 2
        elif rng.random() < lanes and depth > 1:
            sw, lvl = lane, 0
        else:
            sw, lvl = street, 1
        # a cut leaves a strip one block deep, or halves what is deep enough already
        if other <= bmax and size <= 2 * long_ + sw or size < 2 * bmin + sw + 6:
            c = int((size - sw) * (0.5 + (rng.random() - 0.5) * 0.24))
        elif other <= bmax:
            c = rng.randint(min(bmax, long_ - 8), long_)
        else:
            c = rng.randint(bmin, bmax)
            if size > 3 * bmax and rng.random() < 0.5:
                c += rng.randint(bmin, bmax) + street
        if size - sw - c < 14:
            c = (size - sw) // 2
        if rng.random() < 0.5:
            c = size - sw - c
        if cut_x:
            a = (x0 + c, x0 + c + sw - 1, lvl)
            self._split(x0, z0, a[0] - 1, z1, (lines[0], a, lines[2], lines[3]), prm, out, depth + 1)
            self._split(a[1] + 1, z0, x1, z1, (a, lines[1], lines[2], lines[3]), prm, out, depth + 1)
        else:
            a = (z0 + c, z0 + c + sw - 1, lvl)
            self._split(x0, z0, x1, a[0] - 1, (lines[0], lines[1], lines[2], a), prm, out, depth + 1)
            self._split(x0, a[1] + 1, x1, z1, (lines[0], lines[1], a, lines[3]), prm, out, depth + 1)

    def _mill(self, prm):
        """A square with a street round it and four main streets leaving its corners, turned like a mill's arms."""
        (bmin, bmax, long_), a, street, lane, lanes = prm
        (sx0, sz0, sx1, sz1), (W, E, N, S_l), quarters = self._round_square(prm, self._own_rng() if self.seat else self.rng)
        out = [{"x0": sx0, "z0": sz0, "x1": sx1, "z1": sz1, "lines": (W, E, N, S_l), "square": True}]
        for q in quarters:
            if self.seat and q[0] <= self.seat[0] and q[1] <= self.seat[1] and self.seat[2] <= q[2] and self.seat[3] <= q[3]:
                self._carve(*q, prm, out)
            else:
                self._split(*q, prm, out)
        # the arms run out to meet the country
        ext = int(self.R * 1.08)
        self._arms = [(E[0], self.cz - ext, E[1], sz0 - 1), (sx1 + 1, S_l[0], self.cx + ext, S_l[1]), (W[0], sz1 + 1, W[1], self.cz + ext), (self.cx - ext, N[0], sx0 - 1, N[1])]
        return out

    def _own_rng(self):
        return random.Random(hash64(self.seed, "square4", self.t["id"]))

    def _round_square(self, prm, rng):
        """(the square, the streets round it, the four quarters between the main streets: (x0, z0, x1, z1, the streets round each))."""
        (bmin, bmax, long_), a, street, lane, lanes = prm
        S = {"village": 17, "farm": 17, "fishing": 17, "mining": 17, "monastery": 19, "ruins": 17, "fortress": 21, "town": 21, "industrial": 23, "city": 27, "metropolis": 35}.get(self.lay, 19)
        sw, sd = S + rng.randint(-2, 3), S + rng.randint(-2, 3)
        sx0, sz0 = self.cx - sw // 2, self.cz - sd // 2
        sx1, sz1 = sx0 + sw - 1, sz0 + sd - 1
        L = int(self.R * 1.02)
        X0, Z0, X1, Z1 = self.cx - L, self.cz - L, self.cx + L, self.cz + L
        W, E, N, S_l = (sx0 - a, sx0 - 1, 3), (sx1 + 1, sx1 + a, 3), (sz0 - a, sz0 - 1, 3), (sz1 + 1, sz1 + a, 3)
        rim = lambda v, sgn: (v + 1, v + lane, 0) if sgn > 0 else (v - lane, v - 1, 0)           # noqa: E731
        return (sx0, sz0, sx1, sz1), (W, E, N, S_l), [
            (X0, Z0, sx1, sz0 - a - 1, (rim(X0, -1), E, rim(Z0, -1), N)), (sx1 + a + 1, Z0, X1, sz1, (E, rim(X1, 1), rim(Z0, -1), S_l)),
            (sx0, sz1 + a + 1, X1, Z1, (W, rim(X1, 1), S_l, rim(Z1, 1))), (X0, sz0, sx0 - a - 1, Z1, (rim(X0, -1), W, N, rim(Z1, 1)))]

    # ---- the ground of the great works of a metropolis: found first (make_room), and the town is laid round it
    def _carve(self, x0, z0, x1, z1, lines, prm, out):
        """Cut the ground of the works out of its quarter, with a street along each side that has none, and split what is left of the quarter as any other."""
        X0, Z0, X1, Z1 = self.seat
        W, E, N, S = lines
        street = prm[2]
        a, c = (X0 - street, X0 - 1, 1), (X1 + 1, X1 + street, 1)
        if X0 > x0:
            if a[0] - x0 >= 14:
                self._split(x0, z0, a[0] - 1, z1, (W, a, N, S), prm, out, 1)
            x0, W = X0, a
        if X1 < x1:
            if x1 - c[1] >= 14:
                self._split(c[1] + 1, z0, x1, z1, (c, E, N, S), prm, out, 1)
            x1, E = X1, c
        a, c = (Z0 - street, Z0 - 1, 1), (Z1 + 1, Z1 + street, 1)
        if Z0 > z0:
            if a[0] - z0 >= 14:
                self._split(x0, z0, x1, a[0] - 1, (W, E, N, a), prm, out, 1)
            N = a
        if Z1 < z1:
            if z1 - c[1] >= 14:
                self._split(x0, c[1] + 1, x1, z1, (W, E, c, S), prm, out, 1)
            S = c
        out.append({"x0": X0, "z0": Z0, "x1": X1, "z1": Z1, "lines": (W, E, N, S), "reserved_for": "grand_reclaim", "seat": True})

    def _seat_lines(self, c, blk, least, a, street, lo, hi):
        """The streets of a grid along one axis (_axis_lines), but that what lies from lo to hi - the works - is two or three blocks to the cell, and so is what lies
        between it and the main street."""
        lines = [self._line_cells(c, a) + (3,)]
        for sign in (1, -1):
            edge, first, last = (lines[-1][1], lo, hi) if sign > 0 else (lines[0][0], hi, lo)
            mine, k, todo = (first - c) * sign > 0, 1, []
            if mine and edge + sign != first:
                gap = abs(first - edge) - 1
                n = max(1, int(round(gap / float(blk + street))))
                room = gap - n * street
                todo = [(room // n + (q < room % n), True) for q in range(n)]
            while True:
                if edge + sign == first:
                    n = max(1, (hi - lo + 1 + street) // (least + street))
                    room = hi - lo + 1 - (n - 1) * street
                    todo = [(room // n + (q < room % n), q < n - 1) for q in range(n)]
                size, inside = todo.pop(0) if todo else (blk, False)
                width, level = (a, 2) if k % 3 == 0 and not inside else (street, 1)
                at = edge + sign * (size + 1)
                if abs(at - c) > self.R + 4 and not (mine and (last - at) * sign >= 0) and not (mine and at - sign == last):
                    break
                edge = at + sign * (width - 1)
                lines.insert(len(lines) if sign > 0 else 0, (min(at, edge), max(at, edge), level))
                k += 1
        return lines

    def _seats(self, prm):
        """Everywhere the works could stand so that a town can be laid round it: in a quarter between the main streets, on one of them or a block away from it."""
        (bmin, bmax, long_), a, street, lane, lanes = prm
        W, D = SEAT
        r = float(self.t["r"]) * 1.13
        if self.culture in GRID:
            D += 4                                           # (three rows of blocks deep)

            def starts(c, least, most, size):
                for sign, edge in zip((1, -1), self._line_cells(c, a)[::-1]):
                    for gap in [0] + [g for n in (1, 2) for g in range(n * (least + street), n * (most + street) + 1, 3)]:       # (so many blocks of a fair size between it and the main street)
                        at = edge + sign * gap
                        if abs(at - c) + size < r:
                            yield (at + 1, at + size) if sign > 0 else (at - size, at - 1)
            for w, d in ((W, D), (D, W)):
                for x0, x1 in starts(self.cx, long_ - 16, long_, w):
                    for z0, z1 in starts(self.cz, bmin, bmax + 6, d):
                        yield x0, z0, x1, z1
            return
        for (x0, z0, x1, z1, ln) in self._round_square(prm, self._own_rng())[2]:
            for w, d in ((W, D), (D, W)):
                sx, sz = x1 - x0 + 1 - w, z1 - z0 + 1 - d
                for gx in [0] + list(range(street + 14, max(0, sx) + 1, 3)):
                    for gz in [0] + list(range(street + 14, max(0, sz) + 1, 3)):
                        if gx <= sx and gz <= sz:
                            px, pz = (x0 + gx if ln[0][2] == 3 else x1 - gx - w + 1), (z0 + gz if ln[2][2] == 3 else z1 - gz - d + 1)
                            yield px, pz, px + w - 1, pz + d - 1

    def find_seat(self):
        """Where the great works of a metropolis go: ((x0, z0, x1, z1), how many cells of it lie under water), or (None, 0) where the town is too small for them.  Dry
        ground if there is any, as level as can be had, well out from the square but where people can walk to it."""
        lie, cx, cz, r = self.lie, self.cx, self.cz, float(self.t["r"])
        lvl, core, far2, best = float(self.t.get("h") or lie.at(cx, cz)), max(9.0, min(17.0, r * 0.2)), (r * 1.13) ** 2, None
        lim, dear = (self.R + 8) ** 2, 0.0
        if lie.w is not None:                                # (on an island land is dear: then it is the works that stand on made ground, and not the houses)
            at = [lie.wet(cx + x, cz + z) for x in range(-self.R, self.R + 1, 8) for z in range(-self.R, self.R + 1, 8) if x * x + z * z <= self.R * self.R]
            dear = clamp(1.6 - (len(at) - sum(1 for q in at if q)) * 64.0 / 34000.0)
        for (x0, z0, x1, z1) in self._seats(PARAMS["metropolis"]):
            f2 = max((px - cx) ** 2 + (pz - cz) ** 2 for px in (x0, x1) for pz in (z0, z1))
            if f2 > far2:
                continue
            mx, mz, w, d = (x0 + x1) / 2.0, (z0 + z1) / 2.0, x1 - x0, z1 - z0
            hs = [lie.at(x0 + w * i / 4.0, z0 + d * j / 4.0) for i in range(5) for j in range(5)]
            give = max(0.0, math.hypot(max(x0 - 4 - cx, 0, cx - x1 - 4), max(z0 - 4 - cz, 0, cz - z1 - 4)) - core) * 0.136            # (as lie.bench has it)
            level = min(max(sum(hs) / 25.0, lvl - give), lvl + give)
            sc = sum(abs(h - level) for h in hs) / 25.0 * 1.5 + abs(math.hypot(mx - cx, mz - cz) / self.R - 0.66) * 5.0 + max(0.0, math.sqrt(f2) / r - 0.96) * 30.0
            wet = 0
            if lie.w is not None:
                wet = sum(1 for x in range(x0 - 2, x1 + 3, 2) for z in range(z0 - 2, z1 + 3, 2) if lie.wet(x, z))
                n = int(math.hypot(mx - cx, mz - cz) / 5.0)                                 # (and no river between it and the square, if there is a choice)
                sc += (50.0 + wet * 0.06 if wet else 0.0) * (1.0 - dear) + (w * d / 4.0 - wet) * 0.02 * dear + sum(1.2 for i in range(n) if lie.wet(cx + (mx - cx) * i / n, cz + (mz - cz) * i / n))
            open_ = 0.0                                                                    # (somebody has to be able to get to its door)
            for s in ((-1, 1) if w > d else ()):
                z = (z0 if s < 0 else z1) + 3 * s
                open_ = max(open_, sum((x - cx) ** 2 + (z - cz) ** 2 < lim and not lie.wet(x, z) for x in range(x0, x1 + 1, 5)) * 5.0 / w)
            for s in ((-1, 1) if d > w else ()):
                x = (x0 if s < 0 else x1) + 3 * s
                open_ = max(open_, sum((x - cx) ** 2 + (z - cz) ** 2 < lim and not lie.wet(x, z) for z in range(z0, z1 + 1, 5)) * 5.0 / d)
            sc += max(0.0, 0.9 - open_) * 25.0
            if best is None or sc < best[0]:
                best = (sc, (x0, z0, x1, z1), wet)
        return best[1:] if best else (None, 0)

    def _led_to(self, bl):
        """There is always a way to the works: where water lies between it and the square a street is thrown across."""
        st = self.streets
        c0 = min(st, key=lambda c: (c[0] - self.cx) ** 2 + (c[1] - self.cz) ** 2)
        seen, dq = {c0}, deque([c0])
        while dq:
            x, z = dq.popleft()
            for dx, dz in NEIGH:
                c = (x + dx, z + dz)
                if c in st and c not in seen:
                    seen.add(c)
                    dq.append(c)
        x0, z0, x1, z1 = bl["x0"], bl["z0"], bl["x1"], bl["z1"]
        ring = [c for k in (1, 2, 3) for c in [(x, z) for x in range(x0, x1 + 1) for z in (z0 - k, z1 + k)] + [(x, z) for z in range(z0, z1 + 1) for x in (x0 - k, x1 + k)]]
        if sum(c in seen for c in ring) >= 90:
            return
        lim = (self.t["r"] * 1.2) ** 2
        prev, dq = {}, deque()
        for c in [(x, z) for x in range(x0 + 20, x1 - 19) for z in (z0 - 3, z1 + 3)] + [(x, z) for z in range(z0 + 20, z1 - 19) for x in (x0 - 3, x1 + 3)]:
            prev[c] = None
            dq.append(c)
        inside = {(x, z) for q in self._raw for x in range(q["x0"], q["x1"] + 1) for z in range(q["z0"], q["z1"] + 1)}
        while dq:
            c = dq.popleft()
            if c in seen:
                break
            for dx, dz in NEIGH:
                q = (c[0] + dx, c[1] + dz)
                if q not in prev and q not in inside and (q[0] - self.cx) ** 2 + (q[1] - self.cz) ** 2 <= lim:
                    prev[q] = c
                    dq.append(q)
        else:
            return
        while c is not None:
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    q = (c[0] + dx, c[1] + dz)
                    if q not in st and q not in inside:
                        st[q] = _street_material(self.tech, self.culture, 1, self.ruined)
                        self.street_level[q] = 1
                        self.occ[q] = "street"
            c = prev[c]

    def _by_rule(self, prm):
        """A grid, for the peoples who build by rule."""
        (bmin, bmax, long_), a, street, lane, lanes = prm
        g = self.seat
        if g:
            xl = self._seat_lines(self.cx, long_ - 8, long_ - 12, a, street, g[0], g[2])
            zl = self._seat_lines(self.cz, (2 * bmin + 6 + bmax - bmin) // 2, bmin, a, street, g[1], g[3])
        else:
            xl = self._axis_lines(self.cx, self.R, long_ - 12, long_ - 4, a, street, 0.0, True)
            zl = self._axis_lines(self.cz, self.R, bmin + 3, bmax + 3, a, street, 0.0, True)
        self._xl, self._zl = xl, zl
        out = []
        if g:
            i, j = next(k for k, q in enumerate(xl) if q[1] == g[0] - 1), next(k for k, q in enumerate(zl) if q[1] == g[1] - 1)
            out.append({"i": i, "j": j, "x0": g[0], "z0": g[1], "x1": g[2], "z1": g[3], "reserved_for": "grand_reclaim", "seat": True,
                        "lines": (xl[i], next(q for q in xl if q[0] == g[2] + 1), zl[j], next(q for q in zl if q[0] == g[3] + 1))})
        for i in range(len(xl) - 1):
            for j in range(len(zl) - 1):
                x0, x1, z0, z1 = xl[i][1] + 1, xl[i + 1][0] - 1, zl[j][1] + 1, zl[j + 1][0] - 1
                if g and g[0] <= x0 and x1 <= g[2] and g[1] <= z0 and z1 <= g[3]:
                    continue
                if x1 - x0 < 8 or z1 - z0 < 8:
                    continue
                out.append({"i": i, "j": j, "x0": x0, "z0": z0, "x1": x1, "z1": z1, "lines": (xl[i], xl[i + 1], zl[j], zl[j + 1])})
        cxl = [q for q in xl if q[2] == 3][0]
        czl = [q for q in zl if q[2] == 3][0]
        ext = int(self.R * 1.08)
        self._arms = [(cxl[0], self.cz - ext, cxl[1], self.cz + ext), (self.cx - ext, czl[0], self.cx + ext, czl[1])]
        return out

    def _plan_grid(self):
        prm = PARAMS.get(self.lay, PARAMS["town"])
        rule = self.culture in GRID and self.lay in ("town", "city", "metropolis", "industrial", "fortress")
        if self.size >= 2 and not rule:
            k = {2: 0.0, 3: 0.35, 4: 1.0}.get(self.size, 0.0)
            kinds = [q[0] for q in self._megas([])[0]]
            for kind in dict.fromkeys(q for q in kinds if q in GROUND and not (self.seat and q == "grand_reclaim")):
                lo, hi = GROUND[kind]
                k_ = max(k, 0.4) if kind in GREAT_COST else k
                self._want.append((kind, (int(lo[0] + (hi[0] - lo[0]) * k_), int(lo[1] + (hi[1] - lo[1]) * k_))))
            rest = self._want[1:]                                # (what its people is known by has the first choice)
            self.rng.shuffle(rest)
            rest.sort(key=lambda q: q[0] not in ("great_reclaim", "grand_reclaim"))     # (... and where they end the second: it takes more ground than anything)
            self._want[1:] = rest
        wanted = list(self._want)
        raw = self._by_rule(prm) if rule else self._mill(prm)
        if any(q[0] == "grand_reclaim" for q in self._want):         # (there is not the ground for it, for hills or water: a city's, then)
            self._no_grand = True
            lo, hi = GROUND["great_reclaim"]
            self._want = [q if q[0] != "grand_reclaim" else ("great_reclaim", hi) for q in wanted]
            raw = self._mill(prm)
        blocks = []
        lie = self.lie
        for bl in raw:
            x0, z0, x1, z1 = bl["x0"], bl["z0"], bl["x1"], bl["z1"]
            mx, mz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
            dist = math.hypot(mx - self.cx, mz - self.cz)
            if self.seat and (bl.get("seat") or bl.get("square")):                   # (whatever else has to go)
                bl["d"] = dist / self.R
                bl.setdefault("i", int((mx - self.cx) // 26))
                bl.setdefault("j", int((mz - self.cz) // 26))
                blocks.append(bl)
                continue
            near = math.hypot(max(x0 - self.cx, 0, self.cx - x1), max(z0 - self.cz, 0, self.cz - z1))
            if not bl.get("square") and (dist > self.R * 1.0 or near > self.R * 0.86):
                continue
            wet = n = 0
            for x in range(x0, x1 + 1, 4):
                for z in range(z0, z1 + 1, 4):
                    n += 1
                    wet += 1 if lie.wet(x, z) else 0
            if wet > n * 0.55 or lie.fall(x0, z0, x1, z1) > 17.0:
                continue
            bl["d"] = dist / self.R
            bl.setdefault("i", int((mx - self.cx) // 26))
            bl.setdefault("j", int((mz - self.cz) // 26))
            blocks.append(bl)
        if len(blocks) < 2:
            self._plan_lane()
            return
        for (x0, z0, x1, z1) in self._arms:
            self._lay(x0, z0, x1, z1, 3, jetty=True)
        for bl in blocks:
            Wl, El, Nl, Sl = bl["lines"]
            self._lay(Wl[0], Nl[0], Wl[1], Sl[1], Wl[2])
            self._lay(El[0], Nl[0], El[1], Sl[1], El[2])
            self._lay(Wl[0], Nl[0], El[1], Nl[1], Nl[2])
            self._lay(Wl[0], Sl[0], El[1], Sl[1], Sl[2])
        if self.seat:
            self._raw = blocks
            self._led_to(next(bl for bl in blocks if bl.get("seat")))
        blocks = self._joined(blocks)
        if len(blocks) < 2:                                  # (water all but cuts it to pieces: a lane on the piece that is left)
            for d in (self.streets, self.street_level, self.occ, self._on[0], self._on[1]):
                d.clear()
            self._want, self._xl, self._zl = [], None, None
            self._plan_lane()
            return
        self.blocks = blocks
        self._assign_districts(blocks)
        self._left += self._outskirts(blocks)
        self._allocate(blocks)

    def _plan_lane(self):
        """A hamlet: one lane, homes on either side of it, and beside it a green with the well everybody goes to."""
        rng, R = self.rng, self.R
        along_x = rng.random() < 0.5
        L = int(R * 0.95)
        cx, cz, lie = self.cx, self.cz, self.lie
        if along_x:
            self._paint_street(cx - L, cz, cx + L, cz + 1, 1)
        else:
            self._paint_street(cx, cz - L, cx + 1, cz + L, 1)
        base = self._base_tier()

        def lot(pos, w, s, deep):
            """A lot so wide along the lane at pos, on this side of it."""
            if along_x:
                return {"x0": cx + pos, "x1": cx + pos + w - 1, "z0": cz - deep if s == 0 else cz + 2, "z1": cz - 1 if s == 0 else cz + 1 + deep, "rot": S_ if s == 0 else N_}
            return {"z0": cz + pos, "z1": cz + pos + w - 1, "x0": cx - deep if s == 0 else cx + 2, "x1": cx - 1 if s == 0 else cx + 1 + deep, "rot": E_ if s == 0 else W_}
        # the green: on the side that is drier and lies more level
        best = None
        for s in (0, 1):
            g = lot(-6, 13, s, 12)
            wet = sum(lie.wet(x, z) for x in range(g["x0"], g["x1"] + 1, 3) for z in range(g["z0"], g["z1"] + 1, 3))
            q = wet * 5 + lie.fall(g["x0"], g["z0"], g["x1"], g["z1"]) + rng.random()
            if wet <= 1 and (best is None or q < best[0]):
                best = (q, g)
        green = best[1] if best else None
        if green is None:
            self._paint_street(cx - 3, cz - 3, cx + 4, cz + 4, 1)
            self.features.append({"type": "well", "x": cx, "z": cz - 2})
        demand = self.demand()
        plots = []
        pos = -L + 2
        while pos < L - 8:
            w = rng.randint(9, 12)
            for s in (0, 1):
                pl = lot(pos, w, s, 13)
                mx, mz = (pl["x0"] + pl["x1"]) / 2.0, (pl["z0"] + pl["z1"]) / 2.0
                if math.hypot(mx - cx, mz - cz) > R * 0.97:
                    continue
                if green is not None:
                    if pl["x0"] <= green["x1"] + 1 and pl["x1"] >= green["x0"] - 1 and pl["z0"] <= green["z1"] + 1 and pl["z1"] >= green["z0"] - 1:
                        continue                                      # (keep the green free)
                elif pl["x0"] <= cx + 5 and pl["x1"] >= cx - 4 and pl["z0"] <= cz + 5 and pl["z1"] >= cz - 4:
                    continue
                tier = int(round(clamp(base + rng.uniform(-0.6, 0.6), 0, 3)))
                pl.update({"district": "residential" if abs(pos) < L * 0.5 else "farm", "block": 0, "tier": tier, "variant": rng.randint(0, 99)})
                pl["front_d"] = 13
                pl["front_w"] = w
                plots.append(pl)
            pos += w + 2
        self.districts.append({"id": 0, "type": "residential", "tier": int(round(base)), "x0": cx - R, "z0": cz - R, "x1": cx + R, "z1": cz + R, "variant": 0})
        self._assign_stores(plots, demand[:2])
        for pl in plots:
            if not pl.get("assigned"):
                self._assign_home(pl)
        if green is not None:
            green.update({"kind": "plaza", "district": "residential", "block": 0, "tier": int(round(clamp(base, 0, 3))), "variant": rng.randint(0, 99), "bw": 11, "bd": 10, "front_w": 13, "front_d": 12, "store": None,
                          "assigned": True, "label": "Green", "name": "The Green", "extra": {"square": "small"}})
            plots.append(green)
        for pl in plots:
            self._finalize_plot(pl)

    def _lay(self, x0, z0, x1, z1, level, jetty=False):
        """Lay a street: a lesser one stops at the water; a main one goes over a river on a bridge, but into a lake or the sea only as
        far as a jetty goes, where people fish or trade by water."""
        along_x = x1 - x0 > z1 - z0
        if level < 2:
            self._paint_street(x0, z0, x1, z1, level, 0 if along_x else 1)
            return
        mid = (z0 + z1) // 2 if along_x else (x0 + x1) // 2
        lo, hi = (x0, x1) if along_x else (z0, z1)
        wet = [bool(self.lie.wet(q, mid) if along_x else self.lie.wet(mid, q)) for q in range(lo, hi + 1)]
        parts, n, q = [], len(wet), 0
        while q < n:
            k = q
            while k < n and wet[k] == wet[q]:
                k += 1
            parts.append((q, k - 1, wet[q]))
            q = k
        for i, (a, e, w) in enumerate(parts):
            if w:
                if 0 < i < len(parts) - 1 and e - a < 34:
                    pass                                       # (a bridge: land on both sides)
                elif jetty and (self.t.get("coast") or self.type == "fishing"):
                    reach = 13 if self.size < 3 else 19
                    if i > 0:
                        e = min(e, a + reach)
                    elif len(parts) > 1:
                        a = max(a, e - reach)
                    else:
                        continue
                else:
                    continue
            if along_x:
                self._paint_street(lo + a, z0, lo + e, z1, level, 0)
            else:
                self._paint_street(x0, lo + a, x1, lo + e, level, 1)

    def _joined(self, blocks):
        """What water cuts off from the square is not built on: streets no one can walk to are taken up again."""
        start = min(self.streets, key=lambda c: (c[0] - self.cx) ** 2 + (c[1] - self.cz) ** 2)
        seen = {start}
        dq = deque([start])
        while dq:
            x, z = dq.popleft()
            for dx, dz in NEIGH:
                c = (x + dx, z + dz)
                if c in self.streets and c not in seen:
                    seen.add(c)
                    dq.append(c)
        for c in [c for c in self.streets if c not in seen]:
            self.streets.pop(c)
            self.street_level.pop(c, None)
            self.occ.pop(c, None)
        keep = []
        for bl in blocks:
            n = 0
            for x in range(bl["x0"], bl["x1"] + 1, 2):
                n += ((x, bl["z0"] - 1) in seen) + ((x, bl["z1"] + 1) in seen)
            for z in range(bl["z0"], bl["z1"] + 1, 2):
                n += ((bl["x0"] - 1, z) in seen) + ((bl["x1"] + 1, z) in seen)
            if n >= 6:
                keep.append(bl)
        return keep

    def _outskirts(self, blocks):
        """The far side of the outermost streets: a town does not end in a street with houses on one side.  Strips one lot deep, wherever
        there is dry, free ground along a street - the country roads keep their way in."""
        if self.type in ("camp", "hamlet", "ruins") or self.ruined:
            return []
        inner = set()
        for bl in blocks:
            for x in range(bl["x0"], bl["x1"] + 1):
                for z in range(bl["z0"], bl["z1"] + 1):
                    if (x, z) not in self.occ:
                        self.occ[(x, z)] = "plot"
                        inner.add((x, z))
        self._roads_in()
        free = lambda x, z: (x, z) not in self.occ and not self.lie.wet(x, z)                 # noqa: E731
        lim = (self.R * 1.2) ** 2
        out, taken = [], set()
        for bl in sorted(blocks, key=lambda q: (q["d"], q["x0"], q["z0"])):
            Wl, El, Nl, Sl = bl["lines"]
            for side, line in ((N_, Nl), (E_, El), (S_, Sl), (W_, Wl)):
                ns = side in (N_, S_)
                lo, hi = (bl["x0"], bl["x1"]) if ns else (bl["z0"], bl["z1"])
                away = -1 if side in (N_, W_) else 1
                edge = (line[0] if away < 0 else line[1]) + away                              # (the first row of cells beyond the street)
                at = (lambda a, k: (a, edge + away * k)) if ns else (lambda a, k: (edge + away * k, a))
                run = []
                for a in range(lo, hi + 2):
                    deep = 0
                    if a <= hi and at(a, -1) in self.streets:
                        while deep < 16:
                            c = at(a, deep)
                            if c in taken or not free(*c) or (c[0] - self.cx) ** 2 + (c[1] - self.cz) ** 2 > lim:
                                break
                            deep += 1
                    if deep >= 12:
                        run.append((a, deep))
                        continue
                    if len(run) >= 9:
                        a0, a1, D = run[0][0], run[-1][0], min(q[1] for q in run)
                        far = at(a0, D - 1)
                        near = at(a1, 0)
                        x0, x1, z0, z1 = min(far[0], near[0]), max(far[0], near[0]), min(far[1], near[1]), max(far[1], near[1])
                        taken.update((x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1))
                        none = (0, 0, -1)
                        lines = [none, none, none, none]                                      # (west, east, north, south: the street is on the side toward the town)
                        lines[{N_: 3, S_: 2, W_: 1, E_: 0}[side]] = line
                        dt, tier = bl["district"], bl.get("tier", 1)
                        if dt in ("plaza", "civic", "commercial"):
                            dt = "residential"
                        if dt == "residential" and tier and self.rng.random() < 0.4:
                            tier -= 1
                        out.append({"x0": x0, "z0": z0, "x1": x1, "z1": z1, "lines": tuple(lines), "district": dt, "tier": tier, "id": bl["id"], "rid": "%s-%d" % (bl["id"], len(out)),
                                    "variant": bl.get("variant", 0), "quarter": bl.get("quarter"), "strip": True,
                                    "d": math.hypot((x0 + x1) / 2.0 - self.cx, (z0 + z1) / 2.0 - self.cz) / self.R})
                    run = []
        for c in inner:
            self.occ.pop(c, None)
        return out

    def _roads_in(self):
        """Lead every country road from where it reaches the town to the nearest street."""
        for g in self.t.get("gates") or ():
            gx, gz = int(g[0]), int(g[1])
            if (gx, gz) in self.streets:
                continue
            prev = {(gx, gz): None}
            dq = deque([(gx, gz)])
            hit = None
            lim = (math.hypot(gx - self.cx, gz - self.cz) + 6) ** 2
            while dq and len(prev) < 60000:
                c = dq.popleft()
                if c in self.streets and self.street_level.get(c, -1) >= 0:
                    hit = c
                    break
                x, z = c
                for dx, dz in NEIGH:
                    q = (x + dx, z + dz)
                    if q in prev or (q[0] - self.cx) ** 2 + (q[1] - self.cz) ** 2 > lim or self.occ.get(q) == "plot":
                        continue
                    prev[q] = c
                    dq.append(q)
            if hit is None:
                continue
            c = hit
            cells = []
            while c is not None:
                cells.append(c)
                c = prev[c]
            for (x, z) in cells:
                for dx in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        q = (x + dx, z + dz)
                        if q not in self.streets and self.occ.get(q) != "plot":
                            self.streets[q] = _street_material(self.tech, self.culture, 1, self.ruined)
                            self.street_level[q] = 1
                            self.occ[q] = "street"

    # ================================================================== quarters
    def _assign_districts(self, blocks):
        """What each block is, and for whom: trade and the public halls round the square, the works to one side with the poor beside
        them, the rich across the town from both, the rest between - in the greatest cities all of them, whatever the town is worth."""
        rng = self.rng
        typ, base, cult = self.type, self._base_tier(), self.culture
        center = next((q for q in blocks if q.get("square")), None) or min((q for q in blocks if not q.get("seat")), key=lambda q: q["d"])
        center["district"] = "plaza"
        ind = rng.random() * math.tau
        if self.seat:                                        # (the works stand about the great one)
            ind = math.atan2((self.seat[1] + self.seat[3]) / 2.0 - self.cz, (self.seat[0] + self.seat[2]) / 2.0 - self.cx)
        rich = ind + math.pi + rng.uniform(-0.6, 0.6)
        poor = ind + rng.choice((-1.0, 1.0)) * rng.uniform(0.8, 1.2)
        noble = (self.t.get("capital") or typ in ("city", "metropolis")) and cult in ("aurelian", "hearth", "stone", "frost", "sun", "elder")
        turn = lambda a, c: abs((a - c + math.pi) % math.tau - math.pi)                   # noqa: E731
        spread = {4: 2.6, 3: 1.9, 2: 1.0}.get(self.size, 0.4)
        for bl in blocks:
            if bl is center:
                continue
            a = math.atan2((bl["z0"] + bl["z1"]) / 2.0 - self.cz, (bl["x0"] + bl["x1"]) / 2.0 - self.cx)
            d = bl["d"]
            tier = base + rng.uniform(-0.6, 0.6)
            if bl.get("seat") or typ in ("industrial", "metropolis", "city") and turn(a, ind) < (0.75 if typ == "industrial" else 0.55) and d > 0.42:
                dt = "industrial"
            elif d < (0.36 if self.size >= 3 else 0.33) or (self.size >= 3 and d < 0.6 and rng.random() < 0.18):
                dt = "commercial" if rng.random() < 0.68 else "civic"
            elif typ == "farm" and d > 0.5:
                dt = "farm"
            elif typ == "monastery":
                dt = "civic" if d < 0.6 else "farm"
            else:
                dt = "residential"
            if dt == "residential":
                r, p = turn(a, rich), turn(a, poor)
                if r < 0.8:
                    tier += 1.2 - d * 0.5
                tier -= spread * max(0.0, 1.0 - p / 1.1) * (0.5 + 0.6 * d) + max(0.0, d - 0.55) * (0.9 + spread * 0.5)
                if noble and r < 0.5 and 0.35 < d < 0.75:
                    dt, tier = "noble", max(tier, 3.4)
            elif dt == "industrial":
                tier = min(tier, base, 3.0) - 0.6
            else:
                tier += 0.3 - (spread * 0.25 if turn(a, poor) < 0.7 else 0.0)
            tier = int(round(clamp(tier, 0, 4)))
            if dt == "residential" and tier == 0 and self.size >= 2:
                dt = "slum"
            bl["district"], bl["tier"] = dt, tier
        center["tier"] = int(round(clamp(base + 0.6, 1, 4)))
        r = random.Random(hash64(self.seed, "quarters4", self.t["id"]))
        lex = city3.N.CULTURES.get(cult, city3.N.CULTURES["hearth"])
        used = set()
        for k, bl in enumerate(blocks):
            bl["variant"] = int(hash64(self.seed, self.t["id"], "variant", bl["i"] // 2, bl["j"] // 2) % 997)
            bl["id"] = k
            q = bl["quarter"] = self._quarter(bl)
            name = None
            for _ in range(6):
                pat = r.choice(city3.QUARTER_NAMES.get(q, ["{a} Quarter"]))
                pa = (r.choice(lex.get("place_a") or ["Old"]) + r.choice(lex.get("place_b") or ["ton"])).strip()
                fam = (r.choice(lex.get("sur_a") or lex.get("sur") or ["Ash"]) + r.choice(lex.get("sur_b") or [""])).strip()
                name = pat.format(a=pa, s=fam)
                if name not in used:
                    break
            used.add(name)
            bl["qname"] = name
            self.districts.append({"id": k, "type": bl["district"], "tier": bl["tier"], "x0": bl["x0"], "z0": bl["z0"], "x1": bl["x1"], "z1": bl["z1"], "variant": bl["variant"],
                                   "quarter": q, "name": name})

    def _streets_by(self, bl):
        """How much street runs along each side of a block (N, E, S, W)."""
        out = [0, 0, 0, 0]
        for x in range(bl["x0"], bl["x1"] + 1):
            out[N_] += any(self.street_level.get((x, bl["z0"] - k), -1) >= 0 for k in (1, 2, 3))
            out[S_] += any(self.street_level.get((x, bl["z1"] + k), -1) >= 0 for k in (1, 2, 3))
        for z in range(bl["z0"], bl["z1"] + 1):
            out[W_] += any(self.street_level.get((bl["x0"] - k, z), -1) >= 0 for k in (1, 2, 3))
            out[E_] += any(self.street_level.get((bl["x1"] + k, z), -1) >= 0 for k in (1, 2, 3))
        return out

    def _mega_side(self, bl, rot):
        """Toward the square if a street runs there; else the side with the widest, longest street before it."""
        by = self._streets_by(bl)
        span = [bl["x1"] - bl["x0"] + 1, bl["z1"] - bl["z0"] + 1] * 2
        if bl.get("seat"):                                   # (it goes in one way round or the other: before the side with a street at its middle, that toward the square first)
            a, mx, mz = CAT.ARCHETYPES["grand_reclaim"], (bl["x0"] + bl["x1"]) // 2, (bl["z0"] + bl["z1"]) // 2
            door = {N_: (mx, bl["z0"]), S_: (mx, bl["z1"]), E_: (bl["x1"], mz), W_: (bl["x0"], mz)}
            way = lambda q: any(self.street_level.get((door[q][0] + NEIGH[q][0] * k, door[q][1] + NEIGH[q][1] * k), -1) >= 0 for k in range(1, 5))           # noqa: E731
            return max((q for q in (N_, E_, S_, W_) if span[q] - 2 >= a.min_size[0] and span[q ^ 1] - 3 >= a.min_size[1]), key=lambda q: (way(q), by[q] / float(span[q]) + (0.3 if q == rot else 0.0)))
        if by[rot] >= span[rot] * 0.7:
            return rot
        lv = [q[2] for q in (bl["lines"][2], bl["lines"][1], bl["lines"][3], bl["lines"][0])] if bl.get("lines") else [0] * 4
        return max((N_, E_, S_, W_), key=lambda r: (by[r] >= span[r] * 0.7, by[r] / float(span[r]) + 0.2 * lv[r], r == rot))

    def _mega_setback(self, bl, a):
        """Halls of the state and the temple stand back behind their steps."""
        if a.role in ("civic", "temple") and min(bl["x1"] - bl["x0"], bl["z1"] - bl["z0"]) >= max(a.min_size) + 9:
            return 5
        return 2

    def _cut(self, bl, need):
        """Take the end of a block nearer the square for a great building that needs so much of its length; returns what is left of
        the block, built on like any other (None: it takes the whole)."""
        if bl.get("reserved_for") or bl.get("square"):
            return None
        x0, z0, x1, z1 = bl["x0"], bl["z0"], bl["x1"], bl["z1"]
        bw, bd = x1 - x0 + 1, z1 - z0 + 1
        Wl, El, Nl, Sl = bl["lines"]
        wall = lambda v: (v, v, -1)                                                                  # noqa: E731
        if bw >= bd and bw - need >= 15:
            if abs(x0 - self.cx) < abs(x1 - self.cx):
                cut = x0 + need
                rest = dict(bl, x0=cut + 1, lines=(wall(cut), El, Nl, Sl))
                bl["x1"], bl["lines"] = cut - 1, (Wl, wall(cut), Nl, Sl)
            else:
                cut = x1 - need
                rest = dict(bl, x1=cut - 1, lines=(Wl, wall(cut), Nl, Sl))
                bl["x0"], bl["lines"] = cut + 1, (wall(cut), El, Nl, Sl)
        elif bd > bw and bd - need >= 15:
            if abs(z0 - self.cz) < abs(z1 - self.cz):
                cut = z0 + need
                rest = dict(bl, z0=cut + 1, lines=(Wl, El, wall(cut), Sl))
                bl["z1"], bl["lines"] = cut - 1, (Wl, El, Nl, wall(cut))
            else:
                cut = z1 - need
                rest = dict(bl, z1=cut - 1, lines=(Wl, El, Nl, wall(cut)))
                bl["z0"], bl["lines"] = cut + 1, (Wl, El, wall(cut), Sl)
        else:
            return None
        rest.pop("mega", None)
        return rest

    def _great(self, bl, need, place):
        """Place a great building at the end of its block nearer the square, and leave the rest to others."""
        was = {k: bl.get(k) for k in ("x0", "z0", "x1", "z1", "lines")}
        rest = self._cut(bl, need)
        ok = place()
        if not ok:
            bl.update(was)
        elif rest is not None:
            self._left.append(rest)
        return ok

    def _mega_block3(self, bl, a, extra):
        (wl, wh), (dl, dh) = a.size
        return self._great(bl, max(wh, dh) + 5 + self._mega_setback(bl, a), lambda: super(TownPlanner4, self)._mega_block3(bl, a, extra))

    def _mega_block(self, bl, kind, extra):
        need = {"graveyard": 17, "garden": 29, "field": 21, "market_hall": 25, "windmill": 13, "lighthouse": 13, "mine": 15, "deep_hall": 15, "warehouse_big": 21, "longhall": 27,
                "stables": 17, "barracks": 28, "hospital": 29, "apartment": 28, "office": 28, "bank_hq": 28, "hotel": 28, "factory": 29, "cathedral": 32, "palace": 28}.get(kind, 30)
        return self._great(bl, need, lambda: super(TownPlanner4, self)._mega_block(bl, kind, extra) is not False)

    # ================================================================== lots
    def _dense(self, bl):
        if self.type not in URBAN or self.ruined and self.type != "metropolis":
            return False
        dt, tier = bl.get("district"), bl.get("tier", 1)
        if dt in ("noble", "farm"):
            return False
        if dt == "residential":                             # (the town thins out into gardens, the richer quarters sooner)
            edge = {"metropolis": 0.9, "city": 0.8, "industrial": 0.8, "town": 0.7, "fortress": 0.75}[self.type] - (0.14 * max(0, tier - 2))
            return bl.get("d", 0.5) <= edge
        if dt == "industrial" and self.type != "metropolis":
            return False
        return True

    def _subdivide(self, bl):
        out = self._rows(bl)
        while self._left:                                   # (what the great buildings left of theirs)
            out += self._rows(self._left.pop())
        return out

    def _rows(self, bl):
        """The lots of a block, along the streets on its four sides."""
        rng = self.rng
        x0, z0, x1, z1 = bl["x0"], bl["z0"], bl["x1"], bl["z1"]
        bw, bd = x1 - x0 + 1, z1 - z0 + 1
        tier, dist_t = bl.get("tier", 1), bl["district"]
        dense = self._dense(bl)
        gap = 0 if dense else 2 if dist_t == "noble" else 1
        sb = 2 if dense else {"noble": 5, "farm": 3}.get(dist_t, 4 if tier >= 3 and self.size >= 2 else 3)
        if dist_t in ("commercial", "civic", "industrial"):
            sb = 2
        deep = (15 if tier < 3 else 17) if dense else (15 if tier < 3 else 20)
        D = min(bd // 2, deep)
        Dx = min(bw // 2, deep)

        def widths(total):
            if dense:
                lo, hi = {"commercial": (8, 12), "civic": (9, 14), "slum": (6, 9), "industrial": (10, 15)}.get(dist_t, ((7, 9), (7, 10), (8, 11), (9, 13), (10, 14))[tier])
            elif dist_t in ("commercial", "civic", "industrial"):
                lo, hi = 10, 14
            elif dist_t == "farm":
                lo, hi = 13, 18
            elif dist_t == "noble":
                lo, hi = 17, 24
            else:
                lo, hi = ((8, 10), (9, 11), (10, 13), (11, 14), (13, 18))[tier if self.size >= 2 else min(tier, 2)]
            out = []
            left = total
            while left > 0:
                w = rng.randint(lo, hi)
                if left - w - gap < lo:                      # the last ones share what is left
                    if left > hi + 2 and left - gap >= 2 * max(6, lo - 2):
                        a = (left - gap) // 2
                        out += [a, left - gap - a]
                    elif left >= max(6, lo - 3) or not out:
                        out.append(left)
                    else:
                        out[-1] += left + gap
                    break
                out.append(w)
                left -= w + gap
            return out
        plots = []

        def row(side, rot, a0, total):
            acc = a0
            for k, w in enumerate(widths(total)):
                if side == "n":
                    p = {"x0": acc, "z0": z0, "x1": acc + w - 1, "z1": z0 + D - 1}
                elif side == "s":
                    p = {"x0": acc, "z0": z1 - D + 1, "x1": acc + w - 1, "z1": z1}
                elif side == "w":
                    p = {"x0": x0, "z0": acc, "x1": x0 + Dx - 1, "z1": acc + w - 1}
                else:
                    p = {"x0": x1 - Dx + 1, "z0": acc, "x1": x1, "z1": acc + w - 1}
                p.update({"rot": rot, "row": (bl.get("rid", bl["id"]), side), "seq": k})
                plots.append(p)
                acc += w + gap
        if min(bw, bd) < 17:                                 # one row through a shallow block, to the busier street
            Wl, El, Nl, Sl = bl["lines"]
            if max(Nl[2], Sl[2]) >= 0 and (bd <= bw or max(Wl[2], El[2]) < 0):
                D = bd
                row(*(("n", N_) if Nl[2] >= Sl[2] else ("s", S_)), x0, bw)
            else:
                Dx = bw
                row(*(("w", W_) if Wl[2] >= El[2] else ("e", E_)), z0, bd)
        else:
            row("n", N_, x0, bw)
            row("s", S_, x0, bw)
            zz0, zz1 = z0 + D + gap, z1 - D - gap
            if zz1 - zz0 + 1 >= 8:
                row("w", W_, zz0, zz1 - zz0 + 1)
                row("e", E_, zz0, zz1 - zz0 + 1)
        out = []
        lim = (self.R * 1.2 + (7 if self.R < 60 else 0)) ** 2
        for p in plots:
            if any((px - self.cx) ** 2 + (pz - self.cz) ** 2 > lim for px in (p["x0"], p["x1"]) for pz in (p["z0"], p["z1"])):
                continue
            if not self.lie.dry(p["x0"], p["z0"], p["x1"], p["z1"], 1) or self.lie.fall(p["x0"], p["z0"], p["x1"], p["z1"]) > 6.5:
                continue
            front = self._front_cells(p)
            if sum(1 for c in front if c in self.streets) < len(front) * 0.6:
                continue                                      # (the street before it ends at the water)
            p.update({"district": dist_t, "block": bl["id"], "tier": tier, "variant": bl.get("variant", 0), "dense": dense, "sb": sb})
            self._measure(p)
            out.append(p)
        self._lots += out
        return out

    def _front_cells(self, p, k=1):
        r = p["rot"]
        if r in (N_, S_):
            z = p["z0"] - k if r == N_ else p["z1"] + k
            return [(x, z) for x in range(p["x0"], p["x1"] + 1)]
        x = p["x0"] - k if r == W_ else p["x1"] + k
        return [(x, z) for z in range(p["z0"], p["z1"] + 1)]

    def _measure(self, p):
        """front_w and front_d as the older planners read them: they take two off the width for its side margins and three off the
        depth for setback and yard."""
        w, d = p["x1"] - p["x0"] + 1, p["z1"] - p["z0"] + 1
        if p["rot"] not in (N_, S_):
            w, d = d, w
        p["front_w"] = w + (2 if p.get("dense") else 0)
        p["front_d"] = d - (p.get("sb", 2) - 2)

    def _merge_for(self, plots, pl, need_w):
        row = pl.get("row")
        if row is None:
            return False
        seq = sorted((q for q in plots if q.get("row") == row and not q.get("merged")), key=lambda q: q["seq"])
        i = seq.index(pl)
        ns = pl["rot"] in (N_, S_)
        a0, a1 = (pl["x0"], pl["x1"]) if ns else (pl["z0"], pl["z1"])
        take = []
        for q in seq[i + 1:]:
            lo, hi = (q["x0"], q["x1"]) if ns else (q["z0"], q["z1"])
            if q.get("assigned") or lo - a1 > 3:
                break
            a1 = hi
            take.append(q)
            if a1 - a0 + 1 + (2 if pl.get("dense") else 0) >= need_w:
                break
        if not take or a1 - a0 + 1 + (2 if pl.get("dense") else 0) < need_w:
            return False
        pl["x1" if ns else "z1"] = a1
        self._measure(pl)
        for q in take:
            q["merged"] = True
        return True

    def _assign_home(self, pl):
        if not pl.get("dense"):
            super()._assign_home(pl)
            return
        rng = self.rng
        fw, fd = pl["front_w"], pl["front_d"]
        q = self.quarter_of.get(id(pl)) or self._plot_quarter(pl)
        if fw - 2 < 5 or fd - 3 < 5 or (rng.random() < 0.035 and not self.ruined):
            pl["kind"] = "lot"
            pl["assigned"] = True
            return
        fits = lambda a: self._fits_lot(pl, a)                                 # noqa: E731
        a = self._pick(HOMES_DENSE.get(q) or HOMES_DENSE["residential"], fits) or self._pick(HOMES.get(q) or HOMES["residential"], fits) \
            or self._pick([("cottage", 3), ("shack", 1)], fits)
        if a is None:
            pl["kind"] = "lot"
            pl["assigned"] = True
            return
        pl["arch"], pl["kind"] = a.id, a.kind
        (wl, wh), (dl, dh) = a.size
        pl["bw"] = max(a.min_size[0], min(max(wh, 11), fw - 2))
        pl["bd"] = max(a.min_size[1], min(max(dh, 11), fd - 3))
        r = a.residents if a.residents is not None else (1, 4)
        pl["residents"] = rng.randint(r[0], r[1]) if isinstance(r, (tuple, list)) else int(r)
        pl["assigned"] = True

    SMALL = ("village", "farm", "fishing", "mining", "fortress", "monastery")
    _squared = False

    def _allocate(self, blocks):
        """The square of a village is the whole of its middle, as a town's is."""
        center = next((bl for bl in blocks if bl.get("district") == "plaza"), None)
        self._squared = False
        if center is not None and center.get("square") and self.type in self.SMALL and not self.ruined:
            self._squared = bool(self._mega_block(center, "plaza", {"stations": self._plaza_stalls()}))
        super()._allocate(blocks)

    def _assign_specials(self, plots, special):
        """Mills, lights, mines, gardens: as large as their lots allow (arch4/lone.py, arch4/grounds.py)."""
        if self._squared:
            special = [q for q in special if q[0] != "plaza"]
        super()._assign_specials(plots, special)
        for pl in plots:
            if not pl.get("special"):
                continue
            k, w, d = pl["kind"], pl["front_w"] - 2, pl["front_d"] - 3
            if k in ("windmill", "lighthouse"):
                pl["bw"] = pl["bd"] = 9 if min(w, d) >= 9 else 7
            elif k == "mine":
                pl["bw"], pl["bd"] = max(9, min(w, 17)), max(9, min(d, 15))
            elif k in ("garden", "graveyard"):
                pl["bw"], pl["bd"] = max(7, min(w, 21)), max(7, min(d, 18))

    # ------------------------------------------------------------------ rows wall to wall
    def _assign_stores(self, plots, demand):
        """Where androids are made and where they end stand first, in every city that has any: whatever else there is room for."""
        if self.t.get("androids") and not self.ruined and self.type in ("city", "metropolis", "industrial") and self.tech >= 0.7:
            for store, aid in (("android_factory", "android_body_shop"), ("android_recycler", "android_breaker")):
                a = self.cat.get(aid) or CAT.ARCHETYPES.get(aid)
                if a is None or any(p.get("store") == store for p in self.plots + plots):
                    continue
                pl = self._pick_plot(plots, "industrial", a.min_size[0], a.min_size[1])
                if pl is None or not self._fits_lot(pl, a):
                    pl = max((p for p in plots if not p.get("assigned") and not p.get("merged")), key=lambda p: min(p["front_w"] - 2 - a.min_size[0], p["front_d"] - 3 - a.min_size[1]), default=None)
                if pl is not None and self._fits_lot(pl, a):
                    self._take(pl, a, store=store, label=STORES[store]["label"], stations=list(STORES[store]["stations"]))
        # the most needed first, a second of a kind only when every other trade has its place - and never so many that nobody can live here
        first, again = [], []
        for store in demand:
            (again if store in first else first).append(store)
        demand = first + again
        share = HOME_SHARE.get(self.type)
        if share and not self.ruined:
            lots = sum(1 for p in plots if not p.get("assigned") and not p.get("merged"))
            demand = demand[:max(4, int(lots * (1.0 - share) + 0.5))]
        super()._assign_stores(plots, demand)

    def _pack(self):
        """Close up the rows of the dense quarters: houses move together, what is left over becomes a passage to the court or a
        broader house."""
        self._packed = True
        rows = {}
        for p in self._lots:
            if p.get("dense") and not p.get("merged"):
                rows.setdefault(p["row"], []).append(p)
        rng = self.rng
        for key, lst in sorted(rows.items(), key=lambda kv: str(kv[0])):
            lst.sort(key=lambda q: q["seq"])
            run = []
            for p in lst + [None]:
                ns = p is not None and p["rot"] in (N_, S_)
                if p is not None and p.get("kind") != "lot" and p.get("arch") and not p.get("special") and (
                        not run or (run[-1]["x1"] + 1 == p["x0"] if ns else run[-1]["z1"] + 1 == p["z0"])):
                    run.append(p)
                    continue
                if len(run) >= 1:
                    self._pack_run(run, rng)
                run = [p] if p is not None and p.get("kind") != "lot" and p.get("arch") and not p.get("special") else []

    def _pack_run(self, run, rng):
        ns = run[0]["rot"] in (N_, S_)
        a0, a1 = (run[0]["x0"], run[-1]["x1"]) if ns else (run[0]["z0"], run[-1]["z1"])
        total = a1 - a0 + 1
        slack = total - sum(p["bw"] for p in run)
        k = 0
        while slack > 0 and k < 60:                          # broader houses first, as far as each may grow
            p = run[k % len(run)]
            arch = CAT.ARCHETYPES.get(p.get("arch"))
            if arch is not None and p["bw"] < max(arch.size[0][1], 11) + 2:
                p["bw"] += 1
                slack -= 1
            k += 1
        at = rng.randrange(1, len(run)) if slack >= 2 and len(run) > 1 else None
        acc = a0
        if slack >= 2 and at is None:
            acc += slack // 2
        elif slack == 1:
            acc += rng.randint(0, 1)
        for i, p in enumerate(run):
            if at is not None and i == at:
                if slack <= 5:
                    acc += slack
                else:
                    acc += 3
                    slack -= 3
            p["x0" if ns else "z0"] = acc
            p["x1" if ns else "z1"] = acc + p["bw"] - 1
            acc += p["bw"]

    # ------------------------------------------------------------------ specs
    def _finalize_plot(self, pl):
        if not self._packed:
            self._pack()
        kind = pl["kind"]
        if kind == "lot":
            pl["spec"] = None
            self.plots.append(pl)
            return
        a = CAT.ARCHETYPES.get(pl.get("arch")) if pl.get("arch") else None
        rot = pl["rot"]
        bw, bd = pl["bw"], pl["bd"]
        sb = pl.get("sb", 2)
        if kind in ("field", "plaza", "graveyard", "garden"):
            sb = 1
        elif kind == "pagoda":
            sb = 4
        room = (pl["z1"] - pl["z0"] + 1) if rot in (N_, S_) else (pl["x1"] - pl["x0"] + 1)
        sb = max(1, min(sb, room - bd))
        pl["sb"] = sb
        fw, fd = (bw, bd) if rot in (N_, S_) else (bd, bw)
        mid = lambda lo, hi, n: lo + (hi - lo + 1 - n) // 2                      # noqa: E731
        if rot == N_:
            ox0, oz0 = mid(pl["x0"], pl["x1"], fw), pl["z0"] + sb
        elif rot == S_:
            ox0, oz0 = mid(pl["x0"], pl["x1"], fw), pl["z1"] - sb - fd + 1
        elif rot == E_:
            ox0, oz0 = pl["x1"] - sb - fw + 1, mid(pl["z0"], pl["z1"], fd)
        else:
            ox0, oz0 = pl["x0"] + sb, mid(pl["z0"], pl["z1"], fd)
        q = self.quarter_of.get(id(pl)) or self._plot_quarter(pl)
        spec = {"kind": kind, "culture": self.culture, "tier": pl["tier"], "tech": self.tech, "variant": pl.get("variant", 0), "w": bw, "d": bd,
                "seed": int(hash64(self.seed, self.t["id"], "plot4", pl["x0"], pl["z0"]) % 2147483647), "gen": GEN4, "district": pl.get("district"), "quarter": q}
        if a is not None:
            spec["arch"] = a.id
            fl = self._storeys(pl, a)
            if fl:
                spec["floors"] = fl
        if self.era:
            spec["era"] = self.era
        if self._has_grand:
            spec["made"] = 1                                               # (what the works makes of people has got about: arch4/interior.py _made)
        if kind == "field":
            spec["crop"] = pl.get("crop", "wheat")
        if pl.get("special"):
            spec.update(pl.get("extra") or {})
            spec["name"] = pl.get("label")
            if kind == "graveyard":
                spec["graves"] = self._grave_texts()
            if kind == "plaza":
                spec["statue"] = self._statue_text()
                spec["tier"] = max(1, pl["tier"])
        if pl.get("stations"):
            spec["stations"] = list(pl["stations"])
            spec["name"] = pl.get("name")
            spec["store"] = pl.get("label")
            if pl.get("store"):
                spec["store_id"] = pl["store"]
        elif a is not None and a.role not in ("home",) and pl.get("name"):
            spec["name"] = pl.get("name")
        if pl.get("residents") is not None:
            spec["residents"] = pl["residents"]
        elif a is not None:
            spec["residents"] = a.default_residents()
        if self.ruined:
            spec["ruined"] = True
        pl["lot"] = [pl["x0"], pl["z0"], pl["x1"], pl["z1"]]
        pl.update({"x0": ox0, "z0": oz0, "x1": ox0 + fw - 1, "z1": oz0 + fd - 1, "spec": spec, "quarter": q})
        pl["mega"] = bool(pl.get("special")) or kind == "field"
        self.plots.append(pl)
        self._front_path(pl, sb)

    def _storeys(self, pl, a):
        """In the streets built wall to wall houses go up: three to six storeys in a great city, two to four in a town."""
        if not pl.get("dense") or a.role not in ("home", "shop", "craft") or self.ruined:
            return None
        lo, hi = a.floors_for(pl["tier"], self.tech, self.culture, (1, 2))
        up = {"metropolis": 3, "city": 2, "industrial": 1, "town": 1, "fortress": 1}.get(self.type, 0)
        d = math.hypot((pl["x0"] + pl["x1"]) / 2.0 - self.cx, (pl["z0"] + pl["z1"]) / 2.0 - self.cz) / max(1.0, self.R)
        up = up * (1.15 - 0.6 * d) * (0.6 if pl.get("district") == "slum" and self.culture not in ("ashen", "neo") else 1.0)
        if self.culture in ("sun", "verdant", "elder", "frost") and self.tech < 0.75:
            up *= 0.6
        n = self.rng.randint(lo, max(lo, hi)) + int(up * (0.5 + self.rng.random() * 0.8) + 0.3)
        cap = max(hi, {"metropolis": 7, "city": 6, "industrial": 5, "town": 4, "fortress": 4}.get(self.type, 3))
        return max(1, min(n, cap))

    def _front_path(self, pl, sb):
        """The cells from the door to the street."""
        rot = pl["rot"]
        spec = pl.get("spec") or {}
        w = spec.get("w", pl["x1"] - pl["x0"] + 1)
        dl = w // 2
        if rot == N_:
            x, z, dx, dz = pl["x0"] + dl, pl["z0"] - 1, 0, -1
        elif rot == S_:
            x, z, dx, dz = pl["x1"] - dl, pl["z1"] + 1, 0, 1
        elif rot == E_:
            x, z, dx, dz = pl["x1"] + 1, pl["z0"] + dl, 1, 0
        else:
            x, z, dx, dz = pl["x0"] - 1, pl["z1"] - dl, -1, 0
        cells = []
        for k in range(sb + 6):
            c = (x + dx * k, z + dz * k)
            if self.street_level.get(c, -1) >= 0:
                break
            if self.lie.wet(*c):
                cells = []
                break
            cells.append(c)
        else:
            cells = []
        mat = self._path_mat(pl)
        for c in cells:
            if c not in self.streets:
                self.streets[c] = mat
                self.street_level[c] = -1
        pl["path"] = cells
        for x in range(pl["x0"], pl["x1"] + 1):
            for z in range(pl["z0"], pl["z1"] + 1):
                self.occ[(x, z)] = "plot"

    def _approaches(self):
        """The way from the street to every door that has none yet: a flight before a great building as wide as its middle, a footpath
        to what stands off the streets, a footbridge where a stream runs past the front."""
        lvl = self.street_level
        for pl in self.plots:
            spec = pl.get("spec")
            if not spec or spec.get("kind") == "plaza":
                continue
            rot = pl["rot"]
            front = self._front_cells(pl, 1)
            if any(lvl.get(c, -1) >= 0 for c in front[len(front) // 2 - 1:len(front) // 2 + 2]):
                continue
            dx, dz = NEIGH[rot]
            path = pl.get("path") or []
            if not path:
                w = spec.get("w", len(front))
                dl = w // 2
                door = {N_: (pl["x0"] + dl, pl["z0"] - 1), S_: (pl["x1"] - dl, pl["z1"] + 1), E_: (pl["x1"] + 1, pl["z0"] + dl), W_: (pl["x0"] - 1, pl["z1"] - dl)}[rot]
                for k in range(26):
                    c = (door[0] + dx * k, door[1] + dz * k)
                    if lvl.get(c, -1) >= 0 or self.occ.get(c) == "plot":
                        break
                    path.append(c)
                else:
                    c = None
                if c is None or lvl.get(c, -1) < 0:
                    path = self._way_out(door)
                pl["path"] = path
                mat = self._path_mat(pl)
                for c in path:
                    if c not in self.streets:
                        self.streets[c] = mat
                        lvl[c] = -1
                    if self.lie.wet(*c):
                        self.bridge.add(c)
            if not pl.get("mega") or len(path) < 2 or len(path) > 9 or path[0][0] != path[-1][0] and path[0][1] != path[-1][1]:
                continue
            # the whole middle of the front opens on the street
            half = int(clamp(len(front) * 0.3, 1, 9))
            mat = self._path_mat(pl)
            court = []
            for o in range(-half, half + 1):
                if o == 0:
                    continue
                col = [(c[0] + dz * o, c[1] + dx * o) for c in path]
                e = (col[-1][0] + dx, col[-1][1] + dz)
                if lvl.get(e, -1) < 0 or any(c in self.streets or self.occ.get(c) == "plot" or self.lie.wet(*c) for c in col):
                    continue
                for c in col:
                    self.streets[c] = mat
                    lvl[c] = -1
                court.append(col)
            pl["court"] = court

    def _way_out(self, door):
        """The shortest way from a door to a street, round whatever is built on."""
        prev = {door: None}
        dq = deque([door])
        lvl = self.street_level
        while dq and len(prev) < 9000:
            c = dq.popleft()
            for dx, dz in NEIGH:
                q = (c[0] + dx, c[1] + dz)
                if lvl.get(q, -1) >= 0:
                    out = []
                    while c is not None:
                        out.append(c)
                        c = prev[c]
                    return out[::-1]
                if q in prev or self.occ.get(q) == "plot":
                    continue
                prev[q] = c
                dq.append(q)
        return []

    def _path_mat(self, pl):
        c, t = self.culture, pl.get("tier", 1)
        if self.ruined:
            return b("gravel")
        if c == "ashen":
            return b("metal_plate") if t >= 2 else b("cracked_earth")
        if self.tech > 0.8:
            return b("sidewalk")
        return b({"sun": "sandstone", "aurelian": "limestone_bricks" if t >= 2 else "gravel", "elder": "ancient_tiles", "stone": "basalt_bricks" if t >= 2 else "cobble_road",
                  "frost": "planks_dark" if t >= 2 else "path", "verdant": "moss_block" if t >= 2 else "path", "neo": "stone_bricks", "iron": "stone_bricks" if t >= 2 else "cobble_road"}.get(
                      c, "path" if self.tech < 0.5 or t < 2 else "cobble_road"))

    # ================================================================== levels
    def _levels(self):
        """The level of every street cell, in half blocks.  A street climbs along its own middle line in steps that lie square across
        it; crossings and squares are flat; bridges stand over the water, and nowhere is there a step nobody can climb."""
        lie, sy = self.lie, self.sy
        cells = {c for c, q in self.street_level.items() if q >= 0}
        on = self._on
        # the crossings: every stretch of ground two streets share, all of it at one whole level
        cross = {}
        both = {c for c in cells if c in on[0] and c in on[1]}
        for c0 in sorted(both):
            if c0 in cross:
                continue
            part, dq = [c0], deque([c0])
            cross[c0] = None
            while dq:
                x, z = dq.popleft()
                for dx, dz in NEIGH:
                    n = (x + dx, z + dz)
                    if n in both and n not in cross:
                        cross[n] = None
                        part.append(n)
                        dq.append(n)
            mx, mz = sum(c[0] for c in part) / len(part), sum(c[1] for c in part) / len(part)
            v = 2 * lie.y(mx, mz)
            w = max(lie.wet(*c) for c in part)
            if w:
                v = max(v, 2 * (w + 2))
            for c in part:
                cross[c] = v
        # the streets between them, each a row of rungs from kerb to kerb
        lines = {}
        for ax in (0, 1):
            for c, ln in on[ax].items():
                if c in cells:
                    lines.setdefault((ax,) + ln, {}).setdefault(c[ax], []).append(c)
        for (ax, a, e), rungs in sorted(lines.items()):
            mid = (a + e) / 2.0
            pos = sorted(rungs)
            k = 0
            while k < len(pos):
                m = k
                while m + 1 < len(pos) and pos[m + 1] == pos[m] + 1:
                    m += 1
                self._climb(ax, mid, pos[k:m + 1], rungs, cross)
                k = m + 1
        sy.update(cross)
        # what is no straight street (the country roads' last stretch, a camp's trodden ground) comes up to them step by step
        dq = deque(sorted(c for c in sy))
        if not dq and cells:
            c0 = min(cells, key=lambda c: ((c[0] - self.cx) ** 2 + (c[1] - self.cz) ** 2, c))
            sy[c0] = lie.half(*c0)
            dq.append(c0)
        while dq:
            x, z = dq.popleft()
            for dx, dz in NEIGH:
                n = (x + dx, z + dz)
                if n in cells and n not in sy:
                    sy[n] = int(clamp(lie.half(*n), sy[(x, z)] - 1, sy[(x, z)] + 1))
                    dq.append(n)
        up = deque()
        for c in cells:
            w = lie.wet(*c)
            if c not in sy:
                sy[c] = lie.half(*c)
            if w:
                sy[c] = max(sy[c], 2 * (w + 2))
                self.bridge.add(c)
            up.append(c)
        while up:                                            # the ground comes up to whatever stands higher beside it
            x, z = up.popleft()
            s = sy[(x, z)]
            for dx, dz in NEIGH:
                n = (x + dx, z + dz)
                if n in cells and sy[n] < s - 1:
                    sy[n] = s - 1
                    up.append(n)

    def _climb(self, ax, mid, pos, rungs, cross):
        """One unbroken stretch of a street: its rungs follow the land from crossing to crossing."""
        lie, sy, n = self.lie, self.sy, len(pos)
        t = [2.0 * (lie.at(p, mid) if ax == 0 else lie.at(mid, p)) for p in pos]
        fix = [next((cross[c] for c in rungs[p] if c in cross), None) for p in pos]
        lo, hi = [-9999] * n, [9999] * n
        off = [0.0] * n
        for way in (1, -1):
            v = d = None
            for i in (range(n) if way == 1 else range(n - 1, -1, -1)):
                if fix[i] is not None:
                    v, d, miss = fix[i], 0, fix[i] - t[i]
                elif v is not None:
                    d += 1
                    lo[i], hi[i] = max(lo[i], v - d), min(hi[i], v + d)
                    off[i] += miss * max(0.0, 1.0 - d / 10.0)
        s = [fix[i] if fix[i] is not None else int(clamp(math.floor(t[i] + off[i] + 0.5), lo[i], max(lo[i], hi[i]))) for i in range(n)]
        i = 0
        while i < n:                                         # no single odd rung, up and down again
            k = i
            while k + 1 < n and s[k + 1] == s[i]:
                k += 1
            if 0 < i and k < n - 1 and k - i < 3 and s[i - 1] == s[k + 1] and all(f is None for f in fix[i:k + 1]):
                for q in range(i, k + 1):
                    s[q] = s[i - 1]
            i = k + 1
        for i, p in enumerate(pos):                          # over water: the whole width of it, and a ramp on either side
            w = max(lie.wet(*c) for c in rungs[p])
            if w:
                s[i] = max(s[i], 2 * (w + 2))
        for i in range(1, n):
            s[i] = max(s[i], s[i - 1] - 1)
        for i in range(n - 2, -1, -1):
            s[i] = max(s[i], s[i + 1] - 1)
        for i, p in enumerate(pos):
            for c in rungs[p]:
                if c not in cross:
                    sy[c] = max(s[i], sy.get(c, -9999))

    def _stand_plots(self):
        """Every plot takes its level from the street before its door; the path to it climbs what is left."""
        lie, sy, lvl = self.lie, self.sy, self.street_level
        for pl in self.plots:
            x0, z0, x1, z1 = pl["x0"], pl["z0"], pl["x1"], pl["z1"]
            rot = pl.get("rot", 0)
            mean = (lie.at(x0, z0) + lie.at(x1, z0) + lie.at(x0, z1) + lie.at(x1, z1) + 2.0 * lie.at((x0 + x1) / 2.0, (z0 + z1) / 2.0)) / 6.0
            path = pl.get("path") or []
            dx, dz = NEIGH[rot]
            wl = max([lie.wet(x, z) for x in (x0, x1) for z in (z0, z1)] + [lie.wet(*c) for c in path] + [0])
            if path:
                end = path[-1]
                e = (end[0] + dx, end[1] + dz)
                if lvl.get(e, -1) < 0:                       # (a path that turned: whichever street it came out on)
                    e = next(((end[0] + ax, end[1] + az) for ax, az in NEIGH if lvl.get((end[0] + ax, end[1] + az), -1) >= 0), e)
                s = sy.get(e, lie.half(*e))
                n = len(path)
                room = max(0, (n - 1) // 2)
                low = s // 2
                if pl.get("mega") and room and pl.get("court") and pl.get("spec", {}).get("kind") in ("townhall", "temple", "palace", "library", "museum", "court", "cathedral"):
                    low += min(2, room)                      # (steps lead up to it)
                y = int(clamp(int(math.floor(mean + 0.5)), low, max(low, s // 2 + room)))
                y = max(y, wl + 1)
                for col in [path] + (pl.get("court") or []):
                    q = (col[-1][0] + dx, col[-1][1] + dz)
                    r = s if col is path else sy.get(q, s)
                    for i, c in enumerate(col):
                        v = 2 * y + int(round((r - 2 * y) * i / float(n)))
                        if lie.wet(*c):
                            v = max(v, 2 * (lie.wet(*c) + 1))
                        if lvl.get(c, -1) < 0:
                            sy[c] = v
            else:
                y = int(math.floor(mean + 0.5))
                near = [sy[c] for c in self._front_cells(pl, 1) if c in sy]
                if near and pl.get("spec"):
                    y = sorted(near)[len(near) // 2] // 2
            pl["y"] = max(y, wl + 1)
            if not pl.get("spec"):
                continue
            # the ground made level for it: a step before the front, a margin where no wall is shared, a yard behind
            back = 1 if pl.get("dense") else 2
            side = 0 if pl.get("dense") else 1 if pl.get("district") in ("commercial", "civic", "industrial", "slum") or self.size < 2 else 2
            front = 1 if pl.get("dense") or pl.get("sb", 2) <= 2 else 2
            if pl.get("mega") or pl.get("spec", {}).get("kind") in ("field", "plaza", "graveyard", "garden"):
                back = side = front = 1
            m = {rot: front, (rot + 2) & 3: back, (rot + 1) & 3: side, (rot + 3) & 3: side}
            pl["pad"] = [x0 - m[W_], z0 - m[N_], x1 + m[E_], z1 + m[S_]]

    def _yards(self):
        """The open ground between and behind the houses.  It lies as the land lies, but it is banked: from a street, or from the foot of
        a house cut into the hill, it rises and falls a step to a pace at most, so that nobody who steps down behind a house is held
        there.  Where two levels lie too close for a bank, a ladder stands against the wall between them.  self.yard[(x, z)] = the
        level given to a cell."""
        lie, sy, streets, lvl = self.lie, self.sy, self.streets, self.street_level
        house, ring, shared = set(), {}, set()
        for pl in self.plots:
            for x in range(pl["x0"], pl["x1"] + 1):
                for z in range(pl["z0"], pl["z1"] + 1):
                    house.add((x, z))
        for pl in self.plots:
            p = pl.get("pad")
            if not p or not pl.get("spec"):
                continue
            for x in range(p[0], p[2] + 1):
                for z in range(p[1], p[3] + 1):
                    c = (x, z)
                    if c not in house and c not in streets:
                        had = ring.get(c)
                        if had is not None and had != pl["y"]:
                            shared.add(c)                                    # (two margins meet: the lower house's goes to the wall)
                        ring[c] = pl["y"] if had is None else min(had, pl["y"])
        fixed = {c: s >> 1 for c, s in sy.items() if c in streets}
        for c, y in ring.items():
            fixed.setdefault(c, y)
        lim, cx, cz = (self.R * 1.2 + 24) ** 2, self.cx, self.cz
        railed = int(self.t.get("rev") or 0) >= 3            # (towns that know where a rail stands, and that a street may lie half a step higher than its block)
        half = lambda c: sy[c] if c in streets and c in sy else 2 * level[c]                   # noqa: E731

        def cone(sign):
            """How high (sign 1) or low (-1) the ground may lie at a cell and still be a bank from everything laid near it."""
            best = {}
            heap = [(-((sy[c] + 1) >> 1) if railed and sign < 0 and c in streets else sign * y, c) for c, y in fixed.items()]
            heapq.heapify(heap)
            while heap:
                v, c = heapq.heappop(heap)
                if c in best:
                    continue
                best[c] = v
                x, z = c
                for dx, dz in NEIGH:
                    n = (x + dx, z + dz)
                    if n in best or n in house or n in fixed or (n[0] - cx) ** 2 + (n[1] - cz) ** 2 > lim:
                        continue
                    if v + 1 < sign * lie.y(*n):                             # (beyond that the land itself is gentler)
                        heapq.heappush(heap, (v + 1, n))
            return best
        high = cone(1)
        low = cone(-1)
        yard = self.yard = {c: ring[c] for c in shared}
        for n in set(high) | set(low):
            if n in fixed or lie.wet(*n):
                continue
            own = lie.y(*n)
            v = own
            if n in low:
                v = max(v, -low[n])
            if n in high:
                v = min(v, high[n])
            if v != own:
                yard[n] = v
        for (x, z), y in ring.items():                       # no trench between a street and the wall of a house beside it
            up = max([sy[n] for n in ((x + dx, z + dz) for dx, dz in NEIGH) if n in streets and n in sy] or [0]) / 2.0
            if up - y > 1:
                y = yard[(x, z)] = int(math.ceil(up - 1))
                fixed[(x, z)] = y
        # who can still not get back to a street?
        level = dict(fixed)
        shut = {(x, z) for (x, z) in ring if any((x + dx, z + dz) in house for dx, dz in NEIGH)}       # (where a house's trim may stand: no way along its walls)
        for x0, z0, x1, z1 in ((pl["x0"] - 5, pl["z0"] - 5, pl["x1"] + 5, pl["z1"] + 5) for pl in self.plots if pl.get("spec")):
            for x in range(x0, x1 + 1):
                for z in range(z0, z1 + 1):
                    c = (x, z)
                    if c not in level and c not in house and not lie.wet(x, z):
                        level[c] = yard.get(c, lie.y(x, z))
        out = {c for c in level if lvl.get(c, -9) >= -2 or c not in fixed and any((c[0] + dx, c[1] + dz) not in level and (c[0] + dx, c[1] + dz) not in house for dx, dz in NEIGH)}
        dq = deque(sorted(out))
        self._via = via = {}                                 # (how one gets from each cell to a street: the next cell on the way)

        def leads(c, n):
            """Whether one gets from a cell to the next: a step up, or down as far as one may jump - and there is no rail (terrain4._ground4: along whatever falls two from
            a lot, three from a street)."""
            if not railed:
                return -3 <= level[n] - level[c] <= 1
            return -(5 if c in streets else 3 if c in ring and c not in yard else 6) <= half(n) - half(c) <= 2

        def climb():
            while dq:
                x, z = dq.popleft()
                for dx, dz in NEIGH:
                    n = (x + dx, z + dz)
                    if n in level and n not in out and n not in shut and leads(n, (x, z)):
                        out.add(n)
                        via[n] = (x, z)
                        dq.append(n)
        climb()
        self.ladders = []
        for c in sorted(level):
            if c in out or c in shut:
                continue
            pit, todo = {c}, [c]
            best = None
            while todo:
                x, z = todo.pop()
                y = level[(x, z)]
                for f, (dx, dz) in enumerate(NEIGH):
                    n = (x + dx, z + dz)
                    if n not in level or n in shut:
                        continue
                    if n in out:
                        up = (half(n) + 1 >> 1) - y if railed else level[n] - y
                        if 1 < up <= 9 and (best is None or up < best[0]):
                            best = (up, (x, z), f)
                    elif n not in pit and abs(level[n] - y) <= 1:
                        pit.add(n)
                        todo.append(n)
            if best is not None:
                up, (x, z), f = best
                self.ladders.append((x, z, level[(x, z)], up, f))
                self.features.append({"type": "set", "x": x, "z": z, "y": level[(x, z)], "k": "ladder", "b": [(0, 1 + k, 0, LADDER, (f + 2) & 3) for k in range(up)]})
                if railed:                                   # (and where it comes up there is no rail)
                    self.features[-1]["open"] = [(NEIGH[f][0], up + 1, NEIGH[f][1]), (NEIGH[f][0], up, NEIGH[f][1])]
                self.occ.setdefault((x, z), "feature")
                out |= pit
                dq.extend(sorted(pit))
                climb()
            else:
                out |= pit
        # where each yard comes out on the street: kept free of whatever stands along it (one or two places to a yard)
        self.keep = set()
        root = {}

        def root_of(c):
            trail = []
            while c in via and c not in root:
                trail.append(c)
                c = via[c]
            r = root.get(c, c)
            for q in trail:
                root[q] = r
            return r
        left = {c for c in via if lvl.get(c, -9) < -2}
        use = {}
        for c in left:
            r = root_of(c)
            if r in streets:
                use.setdefault(r, []).append(c)
        for r in sorted(use, key=lambda q: (-len(use[q]), q)):
            if not any(c in left for c in use[r]):
                continue
            self.keep.add(r)
            dq2, got = deque([r]), {r}
            while dq2:
                x, z = dq2.popleft()
                y = level[(x, z)]
                for dx, dz in NEIGH:
                    n = (x + dx, z + dz)
                    if n in left and n not in got and -3 <= y - level[n] <= 1:
                        got.add(n)
                        dq2.append(n)
            left -= got

    def _party(self):
        """Which walls each house shares with the next."""
        ok = {}
        for pl in self.plots:
            sp = pl.get("spec")
            a = CAT.ARCHETYPES.get((sp or {}).get("arch"))
            if pl.get("dense") and a is not None and not a.builder and not pl.get("mega"):
                ok[(pl["rot"], pl["x0"], pl["z0"])] = pl
        for (rot, x0, z0), pl in ok.items():
            n = ok.get((rot, pl["x1"] + 1, z0)) if rot in (N_, S_) else ok.get((rot, x0, pl["z1"] + 1))
            if rot == E_ and n is None:                      # (fronts are in line, depths differ: the row's far corner is the shared one)
                n = next((q for (r, qx, qz), q in ok.items() if r == rot and qz == pl["z1"] + 1 and q["x1"] == pl["x1"]), None)
            if rot == S_ and n is None:
                n = next((q for (r, qx, qz), q in ok.items() if r == rot and qx == pl["x1"] + 1 and q["z1"] == pl["z1"]), None)
            if n is None:
                continue
            mine, his = (E_, W_) if rot in (N_, S_) else (S_, N_)
            for q, side in ((pl, mine), (n, his)):
                sp = q["spec"]
                sp["party"] = sorted(set(sp.get("party") or ()) | {side_of(q["rot"], side)})
        # an open lot between houses keeps a pace from their walls: their cornices and sills have that much of it
        for pl in self.plots:
            sp = pl.get("spec")
            a = CAT.ARCHETYPES.get((sp or {}).get("arch"))
            open_ = (sp or {}).get("kind") in ("garden", "graveyard", "field")
            if not sp or not pl.get("dense") or sp.get("kind") == "plaza" or not open_ and a is not None and not a.builder:
                continue
            least = a.min_size[0] if a is not None else 7 if open_ else 99
            along = pl["rot"] in (N_, S_)
            lo, hi = ("x0", "x1") if along else ("z0", "z1")
            for o in self.plots:
                if o is pl or not o.get("spec") or (o["z1"] < pl["z0"] or o["z0"] > pl["z1"] if along else o["x1"] < pl["x0"] or o["x0"] > pl["x1"]):
                    continue
                if pl[hi] - pl[lo] + 1 <= least:
                    if o[hi] == pl[lo] - 1 or o[lo] == pl[hi] + 1:
                        side = (W_ if along else N_) if o[hi] == pl[lo] - 1 else (E_ if along else S_)
                        sp["clip"] = sorted(set(sp.get("clip") or ()) | {side_of(pl["rot"], side)})
                    continue
                if o[hi] == pl[lo] - 1:
                    pl[lo] += 1
                    sp["w"] -= 1
                elif o[lo] == pl[hi] + 1:
                    pl[hi] -= 1
                    sp["w"] -= 1

        # and whatever else stands against a house's side: that side is a wall and no front
        for pl in ok.values():
            along = pl["rot"] in (N_, S_)
            lo, hi = ("x0", "x1") if along else ("z0", "z1")
            for o in self.plots:
                if o is pl or not o.get("spec") or (o["z1"] < pl["z0"] - 1 or o["z0"] > pl["z1"] + 1 if along else o["x1"] < pl["x0"] - 1 or o["x0"] > pl["x1"] + 1):
                    continue
                side = (W_ if along else N_) if o[hi] == pl[lo] - 1 else (E_ if along else S_) if o[lo] == pl[hi] + 1 else None
                if side is not None:
                    sp = pl["spec"]
                    sp["party"] = sorted(set(sp.get("party") or ()) | {side_of(pl["rot"], side)})

        # a slit of a block or two between them: the sills and eaves of one have it
        L = [p for p in self.plots if p.get("spec")]
        L.sort(key=lambda p: p["x0"])
        for i, pl in enumerate(L):
            for o in L[i + 1:]:
                if o["x0"] > pl["x1"] + 3:
                    break
                if o["x0"] >= pl["x1"] + 2 and o["z0"] <= pl["z1"] + 1 and pl["z0"] <= o["z1"] + 1:
                    q, side, r, back = o, W_, pl, E_
                elif o["x0"] <= pl["x1"] + 1 and (2 <= o["z0"] - pl["z1"] <= 3 or 2 <= pl["z0"] - o["z1"] <= 3):
                    q, side, r, back = (o, N_, pl, S_) if o["z0"] > pl["z1"] else (pl, N_, o, S_)
                else:
                    continue
                if side_of(q["rot"], side) == 0:                     # (never a front: its steps are out there)
                    q, side = r, back
                sp = q["spec"]
                if sp.get("kind") != "plaza":
                    sp["clip"] = sorted(set(sp.get("clip") or ()) | {side_of(q["rot"], side)})

    # ================================================================== how streets look
    def _dress_streets(self):
        """Pavements along the fronts, kerbs, lines down the avenues, crossings."""
        if self.type in ("camp",):
            return
        lvl, st, sy = self.street_level, self.streets, self.sy
        # the strip between the fronts and the street belongs to the street where houses stand close to it
        pave = self._pavement()
        for pl in self.plots:
            if not pl.get("spec") or not (pl.get("dense") or pl.get("sb", 9) <= 2) or pl.get("mega") and pl["spec"]["kind"] == "field":
                continue
            sb = pl.get("sb", 2)
            dx, dz = NEIGH[pl["rot"]]
            lot = dict(pl)
            for k in range(1, sb + 1):
                for c in self._front_cells(lot, k):
                    if c in st or self.occ.get(c) == "plot" or self.lie.wet(*c):
                        continue
                    e = next(((c[0] + dx * q, c[1] + dz * q) for q in range(1, sb + 2) if lvl.get((c[0] + dx * q, c[1] + dz * q), -1) >= 0), None)
                    if e is None:
                        continue
                    st[c] = pave
                    lvl[c] = -2                              # (pavement: walked on, never a carriageway)
                    sy[c] = 2 * pl["y"] if k == 1 else sy[e]
        if self.ruined:
            return
        # how far each cell of a street lies from its edge
        far = {}
        dq = deque()
        for c, q in lvl.items():
            if q < 0:
                continue
            if any(lvl.get((c[0] + dx, c[1] + dz), -9) < 0 for dx, dz in NEIGH):
                far[c] = 0
                dq.append(c)
        while dq:
            c = dq.popleft()
            for dx, dz in NEIGH:
                n = (c[0] + dx, c[1] + dz)
                if lvl.get(n, -1) >= 0 and n not in far:
                    far[n] = far[c] + 1
                    dq.append(n)
        self.far = far
        wide = {}
        for (x, z), q in far.items():                        # the half width of the street a cell lies in
            wide[(x, z)] = max([q] + [far.get((x + dx * k, z + dz * k), 0) for dx, dz in NEIGH for k in (1, 2, 3)])
        self.wide = wide
        modern = self.tech > 0.8 and self.culture not in ("ashen",)
        edge = self._kerb()
        for c, q in far.items():
            if c in self.bridge or lvl[c] < 1:
                continue
            if modern:
                if q == 0 and wide[c] >= 2 or q == 1 and wide[c] >= 4:
                    st[c] = b("sidewalk")
            elif q == 0 and wide[c] >= 1 and edge is not None:
                st[c] = edge
        if modern and self.culture != "elder":
            line, zebra, asphalt = b("asphalt_line_yellow"), b("asphalt_zebra"), b("asphalt")
            for (x, z), q in far.items():
                if lvl[(x, z)] < 2 or st.get((x, z)) != asphalt:
                    continue
                for (dx, dz) in ((1, 0), (0, 1)):            # the middle of a straight stretch of an avenue
                    a, e = far.get((x - dx, z - dz)), far.get((x + dx, z + dz))
                    if a is not None and e is not None and q > a and q >= e and all(far.get((x + dz * k, z + dx * k)) == q for k in (-3, -2, -1, 1, 2, 3)):
                        st[(x, z)] = line
            for bl in self.blocks:
                for (x, z, ax) in ((bl["x0"] + 1, bl["z0"] - 1, "z"), (bl["x1"] - 1, bl["z1"] + 1, "z"), (bl["x0"] - 1, bl["z0"] + 1, "x"), (bl["x1"] + 1, bl["z1"] - 1, "x")):
                    if wide.get((x, z), 0) < 3 or lvl.get((x, z), 0) < 1:
                        continue
                    sg = -1 if (ax == "z" and z < bl["z0"]) or (ax == "x" and x < bl["x0"]) else 1
                    for k in range(0, 16):
                        c = (x, z + sg * k) if ax == "z" else (x + sg * k, z)
                        if c not in far:
                            break
                        for o in (0, 1):
                            e = (c[0] + (o if ax == "z" else 0), c[1] + (0 if ax == "z" else o))
                            if st.get(e) in (asphalt, line):
                                st[e] = zebra

    def _pavement(self):
        c = self.culture
        if self.ruined:
            return b("gravel")
        if c == "ashen":
            return b("cracked_earth") if self.wealth < 0.5 else b("metal_plate")
        if self.tech > 0.8:
            return b("sidewalk")
        t = self._base_tier()
        if t < 0.8 or self.tech < 0.2:
            return b({"sun": "sandstone", "stone": "cobble_road", "elder": "ancient_bricks"}.get(c, "path"))
        return b({"hearth": "stone_bricks" if t >= 2 else "cobble_road", "iron": "stone_bricks", "sun": "sandstone_bricks", "frost": "planks_dark" if t < 2.4 else "stone_bricks",
                  "verdant": "moss_block" if t < 2 else "mossy_stone_bricks" if "mossy_stone_bricks" in B.BY_NAME and False else "mossy_cobblestone", "aurelian": "limestone_bricks",
                  "stone": "basalt_bricks" if t >= 2 else "stone_bricks", "neo": "stone_bricks", "elder": "ancient_tiles", "meridian": "sidewalk"}.get(c, "cobble_road"))

    def _kerb(self):
        c, t = self.culture, self._base_tier()
        if t < 1.2 or c == "ashen":
            return None
        return b({"sun": "sandstone_bricks" if t < 3 else "mosaic_tiles", "aurelian": "limestone_bricks" if t < 3 else "marble_tiles", "elder": "ancient_bricks", "stone": "basalt_bricks",
                  "frost": "stone_bricks", "verdant": "mossy_cobblestone", "iron": "polished_granite" if t >= 2 else "stone_bricks"}.get(c, "stone_bricks"))

    # ------------------------------------------------------------------ street furniture
    def _kit(self, kind, x, z, f=0, v=None, up=1, dy=0):
        """A piece (or a post of them) of the kit standing in the street, of the people's own make."""
        d = K.BY_KIND[kind]
        if v is None:
            v = K.variant(self.culture, int(round(self._base_tier()))) if d["vt"] == "style" else 0
        return {"type": "set", "x": x, "z": z, "b": [(0, 1 + dy + i, 0, KID[kind], K.meta(f, v)) for i in range(up)], "k": kind}

    def _put(self, f, taken, r=1):
        x, z = f["x"], f["z"]
        s = self.sy.get((x, z))
        if s is not None and s & 1:                          # (a thing stands on a whole step)
            self.sy[(x, z)] = s - 1
        self.features.append(f)
        taken.add((x, z))

    def _furnish_streets(self):
        """Lamps, trees, seats and the things of a street, along the edges of those wide enough, never before a door."""
        if self.ruined or self.type == "camp":
            return
        rng = random.Random(hash64(self.seed, "streets4", self.t["id"]))
        lvl, sy = self.street_level, self.sy
        far, wide = getattr(self, "far", None) or {}, getattr(self, "wide", None) or {}
        taken = {(f["x"], f["z"]) for f in self.features} | self.keep
        doors = set()
        for pl in self.plots:
            path = pl.get("path") or []
            if path:
                dx, dz = NEIGH[pl["rot"]]
                x, z = path[-1]
                for k in range(-1, 4):
                    for o in (-1, 0, 1):
                        doors.add((x + dx * k + dz * o, z + dz * k + dx * o))
        grid = {}

        def near(c, r):
            gx, gz = c[0] // 8, c[1] // 8
            n = r // 8 + 1
            for ox in range(-n, n + 1):
                for oz in range(-n, n + 1):
                    for o in grid.get((gx + ox, gz + oz), ()):
                        if abs(o[0] - c[0]) + abs(o[1] - c[1]) < r:
                            return True
            return False

        def add(f, r=1):
            self._put(f, taken)
            grid.setdefault((f["x"] // 8, f["z"] // 8), []).append((f["x"], f["z"]))
        edges = []
        for c in sorted(far):
            if far[c] != 0 or lvl[c] < 0 or c in self.bridge or c in doors or c in taken or wide.get(c, 0) < 1:
                continue
            out = next(((dx, dz) for dx, dz in NEIGH if lvl.get((c[0] + dx, c[1] + dz), -9) < 0), None)
            inn = (c[0] - out[0], c[1] - out[1]) if out else None
            if out is None or lvl.get(inn, -1) < 0 or lvl.get((inn[0] - out[0], inn[1] - out[1]), -1) < 0:
                continue
            if abs(sy.get(c, 0) - sy.get(inn, 0)) > 1:
                continue
            edges.append((c, out, NEIGH.index((-out[0], -out[1]))))
        v = K.variant(self.culture, int(round(clamp(self._base_tier(), 0, 4))))
        t = self._base_tier()
        # lamps
        lit = self.tech >= 0.28 or self.culture in ("elder", "neo", "sun")
        gap = 11 if self.tech > 0.62 or self.culture in ("neo", "elder") else 15
        if lit:
            for (c, out, face) in edges:
                if not near(c, gap):
                    add(self._kit("street_light", c[0], c[1], face, v, up=3))
        # trees, benches and the rest between them
        tree = {"neo": "cherry", "elder": "maple_gold", "sun": "palm", "verdant": "jungle", "frost": "spruce", "meridian": "birch", "iron": "oak", "aurelian": "oak", "stone": "spruce",
                "hearth": "maple_red"}.get(self.culture)
        modern = self.tech > 0.62
        old = ["bench", "flower_tub", "notice_board", "trough", "signpost", "handcart", "bench", "goods_bin"]
        new = ["bench", "litter_bin", "flower_tub", "post_box", "flower_tub", "hydrant", "news_stand", "vendor", "bollard", "call_box", "bench", "litter_bin"]
        lst = new if modern else old
        if self.culture == "ashen":
            lst = ["fire_barrel", "bin_bags", "bench", "goods_bin", "part_heap"]
        k = 0
        for (c, out, face) in edges:
            if near(c, 5):
                continue
            k += 1
            big = wide.get(c, 0) >= 2
            if k % 4 == 0 and tree and big and self.tech > 0.3 and t >= 1 and not near(c, 8):
                add({"type": "street_tree", "x": c[0], "z": c[1], "tree": tree, "seed": int(hash64(self.seed, "st4", c[0], c[1]) % 100000)})
            elif k % 3 == 1 or rng.random() < 0.3:
                kind = rng.choice(lst)
                if not big and K.BY_KIND[kind]["tall"] or kind in ("trough", "handcart", "vendor", "news_stand") and self.size < 2 and kind != "trough":
                    kind = "bench"
                vv = {"flower_tub": lambda: rng.randrange(8), "handcart": lambda: rng.choice((1, 2, 14, 26)), "goods_bin": lambda: rng.randrange(6)}.get(kind)
                add(self._kit(kind, c[0], c[1], face, vv() if vv else v))
        # tables before the places one sits down in
        for pl in self.plots:
            sp = pl.get("spec") or {}
            if sp.get("arch") not in ("cafe", "tavern", "restaurant", "tea_house", "noodle_bar", "bakery", "inn", "hotel") or not pl.get("path"):
                continue
            dx, dz = NEIGH[pl["rot"]]
            cells = [c for c in self._front_cells(pl, 2) if lvl.get(c) == -2 and c not in doors and c not in taken]
            for c in cells[1::4][:3]:
                e = (c[0] + dx, c[1] + dz)
                if sy.get(c) is None or sy[c] & 1 or lvl.get(e, -1) < 0 or e in taken:
                    continue
                add(self._kit("parasol_table" if t >= 1 else "table", c[0], c[1], 0, v))
                for sx, sf in ((-1, 1), (1, 3)) if dz else ((-1, 2), (1, 0)):
                    q = (c[0] + sx, c[1]) if dz else (c[0], c[1] + sx)
                    if q in taken or q in doors or lvl.get(q) != -2 or sy.get(q) != sy[c]:
                        continue
                    add(self._kit("chair" if t >= 1 else "stool", q[0], q[1], sf, v))
        # the Prefectures: a torii where the path to each shrine leaves the street
        if self.culture == "neo":
            for pl in self.plots:
                if (pl.get("spec") or {}).get("kind") in ("temple", "pagoda") and len(pl.get("path") or ()) >= 2:
                    px, pz = pl["path"][-1]
                    self.features.append({"type": "torii", "x": px, "z": pz, "rot": pl["rot"]})
        self._taken = taken

    # ------------------------------------------------------------------ behind the houses
    def _courts(self):
        """The ground inside the blocks: trees, washing, garden beds, a shed, what a household keeps outside."""
        if self.ruined:
            return
        rng = random.Random(hash64(self.seed, "courts4", self.t["id"]))
        lie = self.lie
        pads = [pl["pad"] for pl in self.plots if pl.get("pad")]
        pgrid = {}
        for p in pads:
            for gx in range(p[0] // 16, p[2] // 16 + 1):
                for gz in range(p[1] // 16, p[3] // 16 + 1):
                    pgrid.setdefault((gx, gz), []).append(p)

        def open_(x, z, r=1):
            if lie.wet(x, z):
                return False
            for dx in (-r, 0, r):
                for dz in (-r, 0, r):
                    c = (x + dx, z + dz)
                    if c in self.streets or self.occ.get(c) == "plot":
                        return False
                    if any(p[0] <= c[0] <= p[2] and p[1] <= c[1] <= p[3] for p in pgrid.get((c[0] // 16, c[1] // 16), ())):
                        return False
            return True
        trees = {"neo": ["cherry", "maple_red"], "elder": ["maple_gold", "willow"], "hearth": ["oak", "maple_red", "birch"], "verdant": ["jungle", "oak"], "sun": ["palm", "acacia"], "frost": ["spruce", "pine"],
                 "iron": ["oak", "birch"], "aurelian": ["oak", "cherry"], "meridian": ["birch", "oak"], "stone": ["spruce", "oak"], "ashen": ["dead"]}.get(self.culture, ["oak"])
        v = K.variant(self.culture, int(round(clamp(self._base_tier(), 0, 4))))
        for bl in self.blocks:
            if bl.get("square"):
                continue
            spots = [(x, z) for x in range(bl["x0"] + 1, bl["x1"], 3) for z in range(bl["z0"] + 1, bl["z1"], 3)]
            rng.shuffle(spots)
            left = max(2, (bl["x1"] - bl["x0"]) * (bl["z1"] - bl["z0"]) // 110)
            used = []
            for (x, z) in spots:
                if left <= 0:
                    break
                if not open_(x, z, 2) or any(abs(x - a) + abs(z - c) < 5 for (a, c) in used):
                    continue
                y = lie.y(x, z)
                r = rng.random()
                if r < 0.5:
                    self.features.append({"type": "tree", "x": x, "z": z, "y": y, "tree": rng.choice(trees), "seed": int(hash64(self.seed, "ct4", x, z) % 100000)})
                elif r < 0.66 and lie.y(x + 1, z) == y == lie.y(x - 1, z):
                    q = K.meta(0, v)
                    self.features.append({"type": "set", "x": x, "z": z, "y": y, "b": [(-1, 1, 0, KID["washing_line"], q), (0, 1, 0, KID["washing_line"], q), (1, 1, 0, KID["washing_line"], q)], "k": "washing"})
                elif r < 0.84 and self.tech < 0.95 and all(lie.y(x + dx, z + dz) == y for dx in (-1, 0, 1) for dz in (-1, 0, 1)):
                    crop = rng.choice(FIELD_CROPS.get(self.culture, ["wheat"]))
                    cb, fl = B.BY_NAME.get("crop_" + crop), B.BY_NAME.get("farmland")
                    if cb and fl:
                        self.features.append({"type": "set", "x": x, "z": z, "y": y, "k": "bed",
                                              "b": [(dx, 0, dz, fl["id"], 1) for dx in (-1, 0, 1) for dz in (0, 1)] + [(dx, 1, dz, cb["id"], rng.randint(3, 7)) for dx in (-1, 0, 1) for dz in (0, 1)]})
                else:
                    kind = rng.choice(("water_butt", "crate", "bench", "flower_tub", "sacks", "cask", "plant"))
                    self.features.append({"type": "set", "x": x, "z": z, "y": y, "k": kind, "b": [(0, 1, 0, KID[kind], K.meta(rng.randrange(4), v if K.BY_KIND[kind]["vt"] == "style" else rng.randrange(8)))]})
                used.append((x, z))
                left -= 1

    def _water(self):
        """Wells and fountains, as every town has them (city_engine), on a whole step."""
        self.R, R = max(14, self.R), self.R
        super()._water()
        self.R = R
        for f in self.features:
            if f["type"] in ("well", "fountain"):
                s = self.sy.get((f["x"], f["z"]))
                if s is not None and s & 1:
                    self.sy[(f["x"], f["z"])] = s - 1

    def _lamps(self):
        """(_furnish_streets)"""

    def _streetscape(self):
        """(_dress_streets, _furnish_streets)"""


def gates_of(road_ends, town):
    """Where the country roads reach a town: the point of each road's line that crosses the edge of its built ground."""
    R = town["r"] * 1.13
    out = []
    for pts in road_ends:
        prev = None
        for p in pts:                                        # (from the middle outward)
            d = math.hypot(p[0] - town["x"], p[1] - town["z"])
            if d >= R and prev is not None:
                pd = math.hypot(prev[0] - town["x"], prev[1] - town["z"])
                k = (R - pd) / max(1e-6, d - pd)
                out.append((int(round(prev[0] + (p[0] - prev[0]) * k)), int(round(prev[1] + (p[1] - prev[1]) * k))))
                break
            prev = p
    seen = []
    for g in out:
        if all(abs(g[0] - a) + abs(g[1] - c) > 9 for a, c in seen):
            seen.append(g)
    return seen


assert STORES and city3

"""Long journeys over the land: a coarse route planner over the world map.

People who set out for somewhere far - explorers after a rumour, a curious soul walking to a peak they can see,
miners off to a seam their guild has found - plan the way as a traveller reads a map: over square cells of the land
(16 blocks: the world map's own height and biome grid where it has one of that size, sampled with WorldMap.column
where it has not), never through chunks.  Everything comes from the world map - its grid, rivers, lakes, roads and
town sites - so a route can be planned to anywhere, whether or not anyone has been there or the chunks exist yet.

Costs: distance times how hard the ground is to walk (roads and town streets are quick; dense forest, swamp, snow
and mountains slow), plus climbing (up costs more than down, steep slopes more than gentle ones).  Refused: cliffs
(a sheer step between two cells, confirmed by a WorldMap.column sample between them), the sea and lakes (walked
round), and rivers - crossed only on a bridge (where a road crosses the river; the bridge's ends become waypoints),
inside a town (its streets and bridges), or at a ford where the stream is narrow and calm.  A trail field (laid by
expeditions, see sim/explorers.py) makes well-trodden ways cheaper to follow or dearer to repeat.

The planner is A* with a slightly greedy heuristic and runs a little at a time (RouteSearch.step(budget)), like
nav.PathSearch; plan_route() runs one to the end and remembers the result.  Active walkers follow the waypoints with
the local voxel planner between them (ai/journey.py) and report cells that turn out to be blocked (LandMap.block),
which cost more when they plan again.
"""
import heapq
import math
from array import array
from collections import OrderedDict

from ..world.worldmap import BIOMES, BIOME_ID, WATER

SQ2 = math.sqrt(2.0)
CELL = 16                  # route cell (blocks)
CLIFF_SLOPE = 0.62         # rise per block between two cell centres above which the step is looked at more closely
SHEER = 1.05               # ... and refused if half of it climbs more than this per block (a cliff, not a slope)
FORD_W = 2.4               # a river this narrow (half-width) and calm can be waded
BRIDGE_REACH = 22.0        # how far from where a straight line would cross a river a bridge may be, and still be used
N8 = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0), (1, 1, SQ2), (1, -1, SQ2), (-1, 1, SQ2), (-1, -1, SQ2))

LAND, WATERC, SEA = 0, 1, 2
NOWAY = -1.0               # of a step between two cells: it can't be walked
SQUARE = 32                # cells to the side of a square of the land as it is looked at ahead of time (LandMap.survey): 512 blocks
# how much longer a block of each kind of ground takes to cross than open grassland
FACTOR = {"plains": 1.0, "meadow": 1.0, "savanna": 1.05, "beach": 1.1, "tropical_beach": 1.1, "desert": 1.25, "badlands": 1.3,
          "forest": 1.25, "birch_forest": 1.2, "autumn_forest": 1.25, "cherry_grove": 1.15, "highlands": 1.2, "taiga": 1.35,
          "dark_forest": 1.7, "jungle": 1.9, "bamboo_forest": 1.8, "giant_taiga": 1.6, "swamp": 2.0, "snowy_taiga": 1.55,
          "tundra": 1.4, "alpine_meadow": 1.45, "mountains": 1.7, "snowy_peaks": 2.4, "volcanic": 1.7, "wasteland": 1.4,
          "river": 3.0, "ocean": 9.0, "deep_ocean": 9.0}
ROAD_F = 0.55
TOWN_F = 0.75
_B_RIVER = BIOME_ID["river"]
_B_SEA = (BIOME_ID["ocean"], BIOME_ID["deep_ocean"])
_FACT = [FACTOR.get(b, 1.2) for b in BIOMES]


def _seg_cross(ax, az, bx, bz, cx, cz, dx, dz):
    """Where segment a-b crosses segment c-d: (t along a-b, u along c-d) or None."""
    rx, rz = bx - ax, bz - az
    sx, sz = dx - cx, dz - cz
    den = rx * sz - rz * sx
    if abs(den) < 1e-9:
        return None
    qx, qz = cx - ax, cz - az
    t = (qx * sz - qz * sx) / den
    u = (qx * rz - qz * rx) / den
    if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
        return t, u
    return None


class CellInfo:
    __slots__ = ("h", "kind", "f", "road", "town", "biome")

    def __init__(self, h, kind, f, road, town, biome):
        self.h, self.kind, self.f, self.road, self.town, self.biome = h, kind, f, road, town, biome


class LandMap:
    """What a traveller can read off the world map, cached: cells (height, water, how hard the ground is, roads,
    towns), the steps between them (climb, cliffs, river crossings), the bridges, and routes already planned."""

    def __init__(self, wm, cell=CELL):
        self.wm = wm
        self.cell = int(cell)
        self.size = int(wm.size)
        self.N = max(1, self.size // self.cell)
        g = getattr(wm, "grid", None) or {}
        gc = int(getattr(wm, "grid_cell", 16) or 16)
        self.grid_h = g.get("h") if g else None
        self.grid_b = g.get("b") if g else None
        self.g_cell = gc                      # the map's own grid (16 blocks, or 32 in the largest worlds)
        self.g_N = int(g.get("G", 0)) if g else 0
        self.grid_mode = bool(g) and gc == self.cell and self.g_N == self.N
        self.drawn = int(getattr(wm, "worldgen", 1) or 1) >= 4            # (generation 4: lakes with drawn shores)
        self._info = {}
        # what each of the eight steps out of a cell costs (N8), NOWAY where there is none; and what is crossed on it, where something is
        # (cell * 8 + k).  Looked at when somebody asks (steps), and ahead of time, a square of the land at a time, by the processes that make it
        # (survey, adopt).  Only of the country somebody travels in: the largest world has four million cells
        self._rows = {}
        self._squares = {}
        self._cross = {}
        self._shores = {}            # (cell, reach) -> the nearest land to a cell in the water, where somebody has looked for it ahead of time (survey)
        self._n8 = tuple((k, dx, dz, dz * self.N + dx, dx != 0 and dz != 0) for k, (dx, dz, _) in enumerate(N8))
        self._k = {(dx, dz): k for k, (dx, dz, _) in enumerate(N8)}
        self._samples = {}
        self._bridges = None
        self._bridges_by_river = {}
        self.blocked = {}            # cell -> clock time until which walkers found it impassable
        self.version = 0             # bumped when blocked cells change (cached routes go stale)
        self.routes = OrderedDict()  # (start cell, goal cell, mode, version) -> route
        self.stats = {"cells": 0, "edges": 0, "columns": 0, "searches": 0, "expanded": 0}

    # ------------------------------------------------------------------ the map at a point
    def column(self, x, z):
        """WorldMap.column at a 4-block lattice point near (x, z), cached: (height, water level or None, biome, road, bridge)."""
        key = (int(x) >> 2, int(z) >> 2)
        r = self._samples.get(key)
        if r is None:
            px, pz = (key[0] << 2) + 2, (key[1] << 2) + 2
            px = min(max(px, 0), self.size - 1)
            pz = min(max(pz, 0), self.size - 1)
            h, b, info = self.wm.column(px, pz)
            self.stats["columns"] += 1
            water = None
            if info and info.get("water") is not None and h < info["water"]:
                water = info["water"]
            elif b in _B_SEA or h < WATER:
                water = WATER
            if info and info.get("lava") is not None:
                water = info["lava"]                 # (a crater's lava lake: walked round, like water - volcanic worlds only)
            r = (h, water, b, bool(info and info.get("road") is not None), info.get("bridge") if info else None)
            if len(self._samples) > 300000:
                self._samples.clear()
            self._samples[key] = r
        return r

    def height(self, x, z):
        return self.column(x, z)[0]

    def is_water(self, x, z):
        c = self.column(x, z)
        return c[1] is not None and c[4] is None

    def surface(self, x, z):
        """Where a person would stand at (x, z): the top of the ground, a bridge deck, or the water surface."""
        h, water, b, road, bridge = self.column(x, z)
        if bridge is not None:
            return bridge + 1
        if water is not None:
            return water + 1
        return h + 1

    # ------------------------------------------------------------------ cells
    def cell_of(self, x, z):
        cx = min(self.N - 1, max(0, int(x) // self.cell))
        cz = min(self.N - 1, max(0, int(z) // self.cell))
        return cz * self.N + cx

    def center(self, ci):
        h = self.cell // 2
        return (ci % self.N) * self.cell + h, (ci // self.N) * self.cell + h

    def info(self, ci):
        r = self._info.get(ci)
        if r is None:
            r = self._make_info(ci)
            if len(self._info) > 300000:
                self._info.clear()
            self._info[ci] = r
        return r

    def _make_info(self, ci):
        self.stats["cells"] += 1
        x, z = self.center(ci)
        if self.grid_mode:
            h = int(self.grid_h[ci])
            b = int(self.grid_b[ci])
            if b in _B_SEA:
                kind = SEA
            elif b == _B_RIVER or h < WATER:
                kind = WATERC
            else:
                kind = LAND
        else:
            h, water, b, road, bridge = self.column(x, z)
            kind = LAND if water is None or bridge is not None else (SEA if b in _B_SEA else WATERC)
        road = town = False
        wm = self.wm
        feats = wm._seg_index.get((int(x) // 64, int(z) // 64), ())
        half = self.cell * 0.55
        for kind_, ref in feats:
            if kind_ == "road" and not road:
                ri, i = ref
                rd = wm.roads[ri]
                a, c = rd["pts"][i], rd["pts"][i + 1]
                if _pt_seg(x, z, a[0], a[1], c[0], c[1]) < half + rd.get("w", 2.5):
                    road = True
            elif kind_ == "site" and not town:
                st = wm.sites[ref]
                if math.hypot(x - st["x"], z - st["z"]) < st.get("r", 40) * 1.05:
                    town = True
        f = _FACT[b] if 0 <= b < len(_FACT) else 1.2
        if road:
            f = min(f, ROAD_F)
        elif town:
            f = min(f, TOWN_F)
        if kind == WATERC and town:
            kind = LAND                    # a town fills or bridges the river that runs through it
            f = min(f, TOWN_F * 1.4)
        return CellInfo(h, kind, f, road, town, b)

    def passable(self, ci):
        return self.info(ci).kind == LAND

    def nearest_land(self, ci, reach=4):
        """The nearest land cell (ring by ring), for starts and goals that fall in water."""
        if self.passable(ci):
            return ci
        if (ci, reach) in self._shores:
            return self._shores[ci, reach]
        cx, cz = ci % self.N, ci // self.N
        best = None
        for r in range(1, reach + 1):
            for dx in range(-r, r + 1):
                for dz in (-r, r) if abs(dx) != r else range(-r, r + 1):
                    nx, nz = cx + dx, cz + dz
                    if 0 <= nx < self.N and 0 <= nz < self.N:
                        n = nz * self.N + nx
                        if self.passable(n):
                            d = dx * dx + dz * dz
                            if best is None or d < best[0]:
                                best = (d, n)
            if best is not None:
                return best[1]
        return None

    # ------------------------------------------------------------------ rivers and bridges
    def _river_segs(self, x, z):
        key = (int(x) // 64, int(z) // 64)
        cache = self.__dict__.setdefault("_rseg", {})
        r = cache.get(key)
        if r is None:
            r = cache[key] = tuple(ref for kind, ref in self.wm._seg_index.get(key, ()) if kind == "river")
        return r

    def bridges(self):
        """Every place a road crosses a river: [{"ri", "x", "z", "a": [x, z], "b": [x, z], "deck", "w"}] (built once)."""
        if self._bridges is not None:
            return self._bridges
        out = []
        wm = self.wm
        for rdi, rd in enumerate(wm.roads):
            pts = rd["pts"]
            for i in range(len(pts) - 1):
                (ax, az), (bx, bz) = pts[i], pts[i + 1]
                cand = set()
                for (px, pz) in ((ax, az), (bx, bz), ((ax + bx) / 2.0, (az + bz) / 2.0)):
                    cand.update(self._river_segs(px, pz))
                for (ri, k) in cand:
                    r = wm.rivers[ri]
                    (cx, cz), (dx, dz) = r["pts"][k], r["pts"][k + 1]
                    hit = _seg_cross(ax, az, bx, bz, cx, cz, dx, dz)
                    if hit is None:
                        continue
                    t, u = hit
                    x, z = ax + (bx - ax) * t, az + (bz - az) * t
                    if any(o["ri"] == ri and abs(o["x"] - x) + abs(o["z"] - z) < 6 for o in out):
                        continue
                    L = math.hypot(bx - ax, bz - az) or 1.0
                    ux, uz = (bx - ax) / L, (bz - az) / L
                    w = r["w"][k] + (r["w"][k + 1] - r["w"][k]) * u
                    reach = w + 4.0
                    deck = None
                    for s in (-0.5, 0.0, 0.5):
                        c = self.column(x + ux * s * w, z + uz * s * w)
                        if c[4] is not None:
                            deck = c[4]
                            break
                    if deck is None:
                        lv = r["lv"][k]
                        deck = int(max(lv + 2, self.column(x - ux * reach, z - uz * reach)[0]))
                    out.append({"ri": ri, "road": rdi, "x": round(x, 1), "z": round(z, 1), "w": round(w, 2), "deck": int(deck),
                                "a": [round(x - ux * reach, 1), round(z - uz * reach, 1)],
                                "b": [round(x + ux * reach, 1), round(z + uz * reach, 1)]})
        return self._by_river(out)

    def _by_river(self, out):
        by = {}
        for k, br in enumerate(out):
            by.setdefault(br["ri"], []).append(k)
        self._bridges_by_river = by
        self._bridges = out
        return out

    def _crossings(self, ax, az, bx, bz):
        """Rivers the straight way from a to b crosses: [(t, ri, x, z, half-width, calm)] in order along the way."""
        segs = set(self._river_segs(ax, az))
        segs.update(self._river_segs(bx, bz))
        if not segs:
            return ()
        wm = self.wm
        out = []
        for (ri, k) in segs:
            r = wm.rivers[ri]
            (cx, cz), (dx, dz) = r["pts"][k], r["pts"][k + 1]
            hit = _seg_cross(ax, az, bx, bz, cx, cz, dx, dz)
            if hit is None:
                continue
            t, u = hit
            if any(o[1] == ri and abs(o[0] - t) < 0.08 for o in out):
                continue
            w = r["w"][k] + (r["w"][k + 1] - r["w"][k]) * u
            lv = r["lv"]
            calm = lv[k] == lv[k + 1] and (k == 0 or lv[k - 1] == lv[k]) and (k + 2 >= len(lv) or lv[k + 1] == lv[k + 2])
            out.append((t, ri, ax + (bx - ax) * t, az + (bz - az) * t, w, calm))
        out.sort()
        return out

    def _bridge_near(self, ri, x, z, reach=BRIDGE_REACH):
        self.bridges()
        best = None
        for k in self._bridges_by_river.get(ri, ()):
            br = self._bridges[k]
            d = math.hypot(br["x"] - x, br["z"] - z)
            if d <= reach and (best is None or d < best[0]):
                best = (d, k)
        return best[1] if best else None

    def _in_town(self, x, z):
        for kind, ref in self.wm._seg_index.get((int(x) // 64, int(z) // 64), ()):
            if kind == "site":
                st = self.wm.sites[ref]
                if math.hypot(x - st["x"], z - st["z"]) < st.get("r", 40) * 0.95:
                    return True
        return False

    # ------------------------------------------------------------------ steps between cells
    def edge(self, a, b, diag):
        """(cost, crossings) of the step from cell a to neighbouring cell b, or None if it can't be walked."""
        N = self.N
        k = self._k[b % N - a % N, b // N - a // N]
        c = (self._rows.get(a) or self.steps(a))[k]
        return None if c < 0.0 else (c, self._cross.get(a * 8 + k, ()))

    def steps(self, a):
        """What the eight steps out of a cell cost: as the survey of its square found it, or looked at now."""
        cx, cz = a % self.N, a // self.N
        sq = self._squares.get((cx // SQUARE, cz // SQUARE))
        if sq is not None:
            i = ((cz % SQUARE) * SQUARE + cx % SQUARE) * 8
            row = sq[i:i + 8]
        else:
            row = self._look(a, cx, cz)
        if len(self._rows) > 90000:
            self._rows.clear()
        self._rows[a] = row
        return row

    def _look(self, a, cx, cz):
        N, row = self.N, []
        for k, dx, dz, off, diag in self._n8:
            r = self._make_edge(a, a + off, diag) if 0 <= cx + dx < N and 0 <= cz + dz < N else None
            if r is None:
                row.append(NOWAY)
                continue
            if r[1]:
                self._cross[a * 8 + k] = r[1]
            row.append(r[0])
        return row

    # ---- ahead of time: the first who planned a way over country nobody had looked at stood the world still for up to a second.  Squares of the
    # land, worked out in another process from the same map (survey), and taken over (adopt)
    def square_of(self, x, z):
        s = SQUARE * self.cell
        n = (self.N - 1) // SQUARE
        return min(n, max(0, int(x) // s)), min(n, max(0, int(z) // s))

    def survey(self, squares, bridges=False):
        """squares: (x, z) - or (cell, reach, "shore"): where the nearest land to that cell is."""
        N, out, cross = self.N, {}, {}
        found = self.bridges()
        shores = {q[:2]: self.nearest_land(*q[:2]) for q in squares if len(q) == 3}
        for sx, sz in (q for q in squares if len(q) == 2):
            rows = array("d")
            for cz in range(sz * SQUARE, (sz + 1) * SQUARE):
                for cx in range(sx * SQUARE, (sx + 1) * SQUARE):
                    if cx >= N or cz >= N:
                        rows.extend((NOWAY,) * 8)
                        continue
                    a = cz * N + cx
                    row = self._look(a, cx, cz)
                    rows.extend(row)
                    for i in range(a * 8, a * 8 + 8):
                        e = self._cross.get(i)
                        if e:
                            cross[i] = e
            out[(sx, sz)] = rows.tobytes()
        return out, cross, found if bridges else None, shores

    def look_over(self, way):
        """What the points of the land are like that one asks about in making a route of a way (RouteSearch.way): {place: what column() says of it}, for learn()."""
        cells, cross, start, goal, partial = way
        have, self._samples = self._samples, {}
        try:
            make_route(self, cells, cross, start, goal, partial=partial)
        finally:
            new, self._samples = self._samples, have
        have.update(new)
        return new

    def learn(self, points):
        self._samples.update(points)

    def adopt(self, found):
        squares, cross, bridges, shores = found
        self._shores.update(shores)
        if self._bridges is None and bridges is not None:
            self._by_river(bridges)
        self._cross.update(cross)                  # (first what is crossed, then that it is known)
        for sq, rows in squares.items():
            self._squares[sq] = array("d", rows)

    def _make_edge(self, a, b, diag):
        self.stats["edges"] += 1
        ia, ib = self.info(a), self.info(b)
        if ib.kind != LAND or ia.kind != LAND:
            return None
        N = self.N
        if diag:
            # never cut a corner across water: both cells beside the diagonal must be dry
            ax_, az_ = a % N, a // N
            bx_, bz_ = b % N, b // N
            if not self.passable(az_ * N + bx_) and not self.passable(bz_ * N + ax_):
                return None
        ax, az = self.center(a)
        bx, bz = self.center(b)
        dist = self.cell * (SQ2 if diag else 1.0)
        dh = ib.h - ia.h
        graded = ia.road and ib.road
        if abs(dh) / dist > CLIFF_SLOPE and not graded:
            hm = self.height((ax + bx) * 0.5, (az + bz) * 0.5)
            half = dist * 0.5
            if max(abs(hm - ia.h), abs(ib.h - hm)) / half > SHEER:
                return None                          # a cliff: nobody walks up (or down) that
        f = (ia.f + ib.f) * 0.5
        cost = dist * f
        if dh > 0:
            cost += dh * 1.1 + dh * dh / dist * 0.9
        else:
            cost += -dh * 0.3 + dh * dh / dist * 0.4
        cross = []
        for (t, ri, x, z, w, calm) in self._crossings(ax, az, bx, bz):
            if self._in_town(x, z):
                cost += 2.0                          # the town's own streets and bridges
                continue
            k = self._bridge_near(ri, x, z)
            if k is not None:
                br = self._bridges[k]
                pa, pb = br["a"], br["b"]
                if math.hypot(pa[0] - ax, pa[1] - az) > math.hypot(pb[0] - ax, pb[1] - az):
                    pa, pb = pb, pa
                detour = math.hypot(pa[0] - ax, pa[1] - az) + math.hypot(pb[0] - pa[0], pb[1] - pa[1]) + \
                    math.hypot(bx - pb[0], bz - pb[1]) - dist
                cost += max(0.0, detour) * 0.8 + 1.0
                cross.append(("bridge", k, t))
            elif w <= FORD_W and calm:
                cost += 14.0                         # wading a stream
                cross.append(("ford", (round(x, 1), round(z, 1)), t))
            else:
                return None                          # too wide or too wild to cross here, and no bridge near
        if self.drawn and not cross and (self._by_a_lake(a) or self._by_a_lake(b)):
            # (generation 4: a lake's shore is drawn through the cells: an arm of it may lie between two dry middles)
            if any(self.is_water(ax + (bx - ax) * t, az + (bz - az) * t) for t in (0.25, 0.5, 0.75)):
                if not (ia.town or ib.town):
                    return None
                cost += 6.0
        return (cost, tuple(cross))

    def _by_a_lake(self, ci):
        """Does a lake fill a cell, or one of those round it?"""
        lc = getattr(self.wm, "lake_cells", None)
        if not lc:
            return False
        cache = self.__dict__.setdefault("_lakeside", {})
        r = cache.get(ci)
        if r is None:
            x, z = self.center(ci)
            G, c = int(getattr(self.wm, "G", 0) or 0), self.g_cell
            gx, gz = int(x) // c, int(z) // c
            r = cache[ci] = any(0 <= gx + dx < G and 0 <= gz + dz < G and lc.get((gz + dz) * G + gx + dx) is not None for dx in (-1, 0, 1) for dz in (-1, 0, 1))
        return r

    # ------------------------------------------------------------------ blocked cells (found by walkers)
    def block(self, x, z, until):
        ci = self.cell_of(x, z)
        self.blocked[ci] = until
        self.version += 1

    def blocked_at(self, ci, now):
        u = self.blocked.get(ci)
        if u is None:
            return False
        if u < now:
            self.blocked.pop(ci, None)
            return False
        return True

    # ------------------------------------------------------------------ travel
    def factor_at(self, x, z):
        return self.info(self.cell_of(x, z)).f

    def speed_at(self, x, z):
        """How fast (relative to open grassland) one walks here: 1.8 on a road, 0.5 in a swamp."""
        return 1.0 / max(0.3, self.factor_at(x, z))


def _pt_seg(px, pz, ax, az, bx, bz):
    vx, vz = bx - ax, bz - az
    L2 = vx * vx + vz * vz
    if L2 <= 1e-9:
        return math.hypot(px - ax, pz - az)
    t = max(0.0, min(1.0, ((px - ax) * vx + (pz - az) * vz) / L2))
    return math.hypot(px - ax - vx * t, pz - az - vz * t)


# ---------------------------------------------------------------------------
class RouteSearch:
    """A* over route cells from (x, z) start to (x, z) goal that can run a little at a time.  When done, .result is
    the route (see make_route) or None; .partial() gives the way to the reachable cell closest to the goal.

    trail(x, z) -> strength of the trail field there; trail_mode "follow" makes trodden ways cheaper, "avoid" dearer.
    near: accept any cell within that many blocks of the goal."""

    def __init__(self, lm, start, goal, max_nodes=9000, near=0.0, trail=None, trail_mode=None, now=0.0):
        self.lm = lm
        self.start_xz = (float(start[0]), float(start[1]))
        self.goal_xz = (float(goal[0]), float(goal[1]))
        self.max_nodes = max_nodes
        self.near = near
        self.trail = trail
        self.trail_mode = trail_mode
        self.now = now
        self.done = False
        self.failed = False
        self.result = None
        self.expanded = 0
        s = lm.nearest_land(lm.cell_of(*self.start_xz))
        g = lm.nearest_land(lm.cell_of(*self.goal_xz), reach=6)
        if s is None or g is None:
            self.done = self.failed = True
            return
        self.s, self.g = s, g
        self.gx, self.gz = lm.center(g)
        self.open = [(self._h(s), 0.0, s)]
        self.came = {s: None}
        self.gcost = {s: 0.0}
        self.cross = {}
        self.far, self.tread = {}, {}
        self.end = None              # (the cell it ended in)
        self.bare = False            # (only which cells the way leads over is wanted: way())
        self.best = (self._h(s), s)
        lm.stats["searches"] += 1

    def _h(self, ci):
        x, z = self.lm.center(ci)
        return math.hypot(x - self.gx, z - self.gz) * 1.08

    def step(self, budget):
        if self.done:
            return True
        lm = self.lm
        N = lm.N
        openh, came, gcost, cross = self.open, self.came, self.gcost, self.cross
        trail, now = self.trail, self.now
        follow = self.trail_mode == "follow"
        blocked = lm.blocked
        rows, crossed, steps, n8 = lm._rows, lm._cross, lm.steps, lm._n8
        far, tread = self.far, self.tread              # (of a cell, for as long as this search runs: how far it still is from there; what the trail makes of a step on to it)
        cell, half = lm.cell, lm.cell // 2
        gx, gz = self.gx, self.gz
        pop, push, hypot = heapq.heappop, heapq.heappush, math.hypot
        g = self.g
        near2 = self.near * self.near
        best = self.best
        n = 0
        left = min(budget, self.max_nodes - self.expanded)
        while openh and n < left:
            f, gc, cur = pop(openh)
            if gc > gcost.get(cur, 1e18) + 1e-9:
                continue
            n += 1
            hd = f - gc
            if hd < best[0]:
                best = (hd, cur)
            arrived = cur == g
            cx, cz = cur % N, cur // N
            if not arrived and near2 > 0:
                arrived = (cx * cell + half - gx) ** 2 + (cz * cell + half - gz) ** 2 <= near2
            if arrived:
                self.best = best
                self.expanded += n
                lm.stats["expanded"] += n
                self.end = cur
                if not self.bare:
                    self.result = self._route(cur)
                self.done = True
                return True
            i0 = cur * 8
            for (k, _dx, _dz, off, _d), c in zip(n8, rows.get(cur) or steps(cur)):
                if c < 0.0:
                    continue
                nb = cur + off
                if blocked and nb in blocked and lm.blocked_at(nb, now):
                    c *= 4.0
                if trail is not None:
                    m = tread.get(nb)
                    if m is None:
                        s = trail((nb % N) * cell + half, (nb // N) * cell + half)
                        m = tread[nb] = (0.0 if not s > 0.02 else (1.0 - 0.3 * min(1.0, s)) if follow else (1.0 + 0.4 * min(2.0, s)))
                    if m:
                        c *= m
                ng = gc + c
                if ng < gcost.get(nb, 1e18):
                    gcost[nb] = ng
                    came[nb] = cur
                    e = crossed.get(i0 + k)
                    if e:
                        cross[nb] = e
                    elif nb in cross:
                        del cross[nb]
                    h = far.get(nb)
                    if h is None:
                        h = far[nb] = hypot((nb % N) * cell + half - gx, (nb // N) * cell + half - gz) * 1.08
                    push(openh, (ng + h, ng, nb))
        self.best = best
        self.expanded += n
        lm.stats["expanded"] += n
        if openh and self.expanded < self.max_nodes:
            return False
        self.done = True
        return True

    def run(self):
        while not self.done:
            self.step(1 << 30)
        return self.result

    def way(self):
        """The cells it leads over and what is crossed on them, and whether it ends short of the goal - what make_route wants to know; None: there is no way."""
        self.bare = True
        self.run()
        if self.failed:
            return None
        cells, c = [], self.best[1] if self.end is None else self.end
        while c is not None:
            cells.append(c)
            c = self.came[c]
        cells.reverse()
        return cells, {c: self.cross[c] for c in cells if c in self.cross}, self.start_xz, None if self.end is None else self.goal_xz, self.end is None

    def route(self):
        """The route of a search that has run to its end - or to the cell nearest the goal, if there is no way to it (as plan_route)."""
        return self.partial() if self.end is None else self._route(self.end)

    def partial(self):
        if self.failed or not hasattr(self, "came"):
            return None
        return self._route(self.best[1], partial=True)

    def _route(self, end, partial=False):
        cells = []
        c = end
        while c is not None:
            cells.append(c)
            c = self.came[c]
        cells.reverse()
        return make_route(self.lm, cells, self.cross, self.start_xz, None if partial else self.goal_xz,
                          cost=self.gcost.get(end, 0.0), partial=partial)


def make_route(lm, cells, cross, start_xz, goal_xz, cost=0.0, partial=False):
    """Waypoints from a chain of cells: {"pts": [[x, y, z, flag], ...], "len", "cost", "partial", "crossings"}.
    flag: "" (open ground), "road", "bridge" (the two ends of a bridge's deck) or "ford"."""
    pts = [[round(start_xz[0], 1), lm.surface(*start_xz), round(start_xz[1], 1), ""]]
    crossings = []
    bridges = lm.bridges()
    for k, ci in enumerate(cells):
        x, z = lm.center(ci)
        for kind, ref, t in cross.get(ci, ()):
            if kind == "bridge":
                br = bridges[ref]
                pa, pb = br["a"], br["b"]
                last = pts[-1]
                if math.hypot(pa[0] - last[0], pa[1] - last[2]) > math.hypot(pb[0] - last[0], pb[1] - last[2]):
                    pa, pb = pb, pa
                pts.append([pa[0], lm.surface(pa[0], pa[1]), pa[1], "bridge"])
                pts.append([pb[0], lm.surface(pb[0], pb[1]), pb[1], "bridge"])
                crossings.append({"kind": "bridge", "x": br["x"], "z": br["z"], "deck": br["deck"], "river": br["ri"]})
            else:
                fx, fz = ref
                pts.append([fx, lm.surface(fx, fz), fz, "ford"])
                crossings.append({"kind": "ford", "x": fx, "z": fz})
        if k == 0 or (k == len(cells) - 1 and goal_xz is not None):
            continue                                    # (the exact start and goal points stand for these cells)
        inf = lm.info(ci)
        pts.append([x, lm.surface(x, z) if not lm.grid_mode else inf.h + 1, z, "road" if inf.road else ""])
    if goal_xz is not None:
        pts.append([round(goal_xz[0], 1), lm.surface(*goal_xz), round(goal_xz[1], 1), ""])
    pts = simplify(pts)
    if lm.drawn:
        pts = round_pools(lm, pts)
    length = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]) for i in range(len(pts) - 1))
    return {"pts": pts, "len": round(length, 1), "cost": round(cost, 1), "partial": partial, "crossings": crossings}


def round_pools(lm, pts):
    """A pool or an arm of a lake lies on the straight way between two waypoints: a waypoint beside it, if there is dry ground there."""
    def wet(a, b):
        L = math.hypot(b[0] - a[0], b[2] - a[2])
        n = max(1, int(L // 3))
        return any(lm.is_water(a[0] + (b[0] - a[0]) * k / n, a[2] + (b[2] - a[2]) * k / n) for k in range(n + 1))
    out = [pts[0]]
    for q in pts[1:]:
        p = out[-1]
        if not (p[3] in ("bridge", "ford") and q[3] in ("bridge", "ford")) and wet(p, q):
            L = math.hypot(q[0] - p[0], q[2] - p[2]) or 1.0
            nx, nz = -(q[2] - p[2]) / L, (q[0] - p[0]) / L
            best = None
            for t in (0.5, 0.3, 0.7):
                for off in (5.0, -5.0, 9.0, -9.0, 14.0, -14.0):
                    x, z = p[0] + (q[0] - p[0]) * t + nx * off, p[2] + (q[2] - p[2]) * t + nz * off
                    if lm.is_water(x, z):
                        continue
                    m = [round(x, 1), lm.surface(x, z), round(z, 1), ""]
                    if abs(m[1] - p[1]) > 14 or wet(p, m) or wet(m, q):
                        continue
                    best = m
                    break
                if best:
                    break
            if best:
                out.append(best)
        out.append(q)
    return out


def simplify(pts, max_seg=34.0):
    """Drop waypoints that lie on a straight line between their neighbours (never bridge or ford points), keeping
    legs short enough for the local planner."""
    if len(pts) < 3:
        return pts
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        p, q, r = out[-1], pts[i], pts[i + 1]
        if q[3] in ("bridge", "ford") or r[3] in ("bridge", "ford") or p[3] in ("bridge", "ford"):
            out.append(q)
            continue
        d1x, d1z = q[0] - p[0], q[2] - p[2]
        d2x, d2z = r[0] - q[0], r[2] - q[2]
        straight = abs(d1x * d2z - d1z * d2x) < 1e-6 and d1x * d2x + d1z * d2z > 0
        if straight and math.hypot(r[0] - p[0], r[2] - p[2]) <= max_seg and q[3] == r[3]:
            continue
        out.append(q)
    out.append(pts[-1])
    return out


# ---------------------------------------------------------------------------
_MAPS = {}


def landmap(wm):
    """The shared LandMap of a world map (one per map object)."""
    lm = _MAPS.get(id(wm))
    if lm is None or lm.wm is not wm:
        if len(_MAPS) > 4:
            _MAPS.clear()
        lm = LandMap(wm)
        _MAPS[id(wm)] = lm
    return lm


class Survey:
    """The land looked at ahead of time by the processes that make it, square after square while they have little else to do: the country round
    the player, and what lies between a party and where it means to go.  (Whoever plans a way over a square nobody has looked at yet looks at
    it then, as ever.)"""
    ROUND = 1000.0            # blocks round the player
    BESIDE = 330.0            # ... and on either side of the straight way of somebody who means to travel
    AT_ONCE = 2               # squares given to a process at a time

    def __init__(self, session):
        self.s = session
        self.wanted = OrderedDict()           # squares to be looked at: those a way waits for first
        self.asked = set()                    # ... that have been, or are being
        self.out = []
        self.at = None
        self.lm = None
        self.off = False

    def _land(self):
        if self.lm is None and not self.off:
            w = self.s.world
            if getattr(w, "pool_kind", None) == "process" and w.pool is not None and int(getattr(self.s.wm, "version", 1) or 1) >= 2:
                self.lm = landmap(self.s.wm)
            else:
                self.off = True
        return self.lm if not self.off else None

    def between(self, start, goal):
        """The squares a way from start to goal (x, z) will lead over."""
        lm = self._land()
        if lm is None:
            return ()
        s = SQUARE * lm.cell
        reach = self.BESIDE + s * 0.71
        (ax, az), (bx, bz) = lm.square_of(min(start[0], goal[0]) - self.BESIDE, min(start[1], goal[1]) - self.BESIDE), lm.square_of(max(start[0], goal[0]) + self.BESIDE, max(start[1], goal[1]) + self.BESIDE)
        return tuple((x, z) for x in range(ax, bx + 1) for z in range(az, bz + 1)
                     if _pt_seg((x + 0.5) * s, (z + 0.5) * s, start[0], start[1], goal[0], goal[1]) <= reach)

    def shores(self, start, goal):
        """Where a way from start to goal begins and ends, as RouteSearch looks for it - for somebody else to look for: over a lake it asks a hundred places."""
        lm = self._land()
        return () if lm is None else ((lm.cell_of(*start), 4, "shore"), (lm.cell_of(*goal), 6, "shore"))

    def known(self, squares):
        """Have these been looked at?  If not they are next.  (True where there is nobody to look at them.)"""
        if self.off or self.lm is None:
            return True
        have, ok = self.lm._squares, True
        for q in squares:
            if q not in have if len(q) == 2 else q[:2] not in self.lm._shores:
                ok = False
                if q not in self.asked:
                    self.wanted[q] = True
                    self.wanted.move_to_end(q, last=False)
        return ok

    def busy(self):
        return not self.off and (self.lm is None or bool(self.wanted or self.out))

    def step(self):
        """(in the game's own thread, every step)"""
        lm = self._land()
        if lm is None:
            return
        p = self.s.player
        if p is not None:
            at = lm.square_of(p.pos[0], p.pos[2])
            if at != self.at:
                self.at = at
                s = SQUARE * lm.cell
                (ax, az), (bx, bz) = lm.square_of(p.pos[0] - self.ROUND, p.pos[2] - self.ROUND), lm.square_of(p.pos[0] + self.ROUND, p.pos[2] + self.ROUND)
                near = sorted((math.hypot((x + 0.5) * s - p.pos[0], (z + 0.5) * s - p.pos[2]), x, z) for x in range(ax, bx + 1) for z in range(az, bz + 1))
                for d, x, z in near:
                    if d <= self.ROUND and (x, z) not in self.asked:
                        self.wanted.setdefault((x, z), True)
        if self.out:
            keep = []
            for f in self.out:
                if not f.done():
                    keep.append(f)
                    continue
                try:
                    lm.adopt(f.result())
                except Exception:                      # (the world is closing, or the pool has broken: then it is looked at when somebody asks)
                    self.off = True
            self.out = keep
        w = self.s.world
        if self.wanted and not self.off and len(self.out) < 2 and len(w.pending) < 3 and w.pool is not None:
            from ..world import gen as G
            some = []
            while self.wanted and len(some) < self.AT_ONCE:
                q = self.wanted.popitem(last=False)[0]
                if q not in self.asked:
                    self.asked.add(q)
                    some.append(q)
            if some:
                try:
                    self.out.append(w.pool.submit(G.worker_survey, some, lm._bridges is None))
                except Exception:
                    self.off = True


def plan_elsewhere(world, lm, start, goal, max_nodes):
    """The way from (x, z) start to (x, z) goal worked out by one of the processes that make the land, while whoever asks waits for it: over half a
    large world it takes seconds, and in the game's own process everything in it went at half its pace for as long.  It is among the ways that are
    known afterwards (plan_route)."""
    key = (lm.cell_of(*start), lm.cell_of(*goal), None, lm.version, 0)
    if key in lm.routes or getattr(world, "pool_kind", None) != "process" or world.pool is None:
        return
    from ..world import gen as G
    try:
        r = world.pool.submit(G.worker_route, start, goal, max_nodes, dict(lm.blocked)).result(60)
    except Exception:                                  # (the world is closing, or the pool has broken: it is worked out here then)
        return
    if r is not None:
        lm.routes[key] = r


def plan_route(lm, start, goal, max_nodes=9000, near=0.0, trail=None, trail_mode=None, now=0.0, allow_partial=True):
    """Plan a route from (x, z) start to (x, z) goal at once (cached).  Returns the route dict or None."""
    key = (lm.cell_of(*start), lm.cell_of(*goal), trail_mode, lm.version, int(near))
    hit = lm.routes.get(key)
    if hit is not None and trail is None:
        lm.routes.move_to_end(key)
        return _rebase(lm, hit, start, goal)
    rs = RouteSearch(lm, start, goal, max_nodes=max_nodes, near=near, trail=trail, trail_mode=trail_mode, now=now)
    res = rs.run()
    if res is None and allow_partial:
        res = rs.partial()
    if res is not None and trail is None:
        lm.routes[key] = res
        if len(lm.routes) > 160:
            lm.routes.popitem(last=False)
    return res


def _rebase(lm, route, start, goal):
    """A cached route between the same cells, with this trip's exact start and goal."""
    pts = [list(p) for p in route["pts"]]
    if pts:
        pts[0] = [round(start[0], 1), lm.surface(*start), round(start[1], 1), pts[0][3]]
        if not route.get("partial"):
            pts[-1] = [round(goal[0], 1), lm.surface(*goal), round(goal[1], 1), pts[-1][3]]
    out = dict(route)
    out["pts"] = pts
    return out


def route_length(pts, i0=0):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][2] - pts[i][2]) for i in range(i0, len(pts) - 1))


def walk_time(lm, pts, speed=1.45, i0=0):
    """Game seconds a walker at `speed` blocks per second on open grassland needs for the route (terrain-weighted)."""
    t = 0.0
    for i in range(i0, len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        d = math.hypot(b[0] - a[0], b[2] - a[2])
        f = lm.factor_at((a[0] + b[0]) * 0.5, (a[2] + b[2]) * 0.5)
        if a[3] == "ford" or b[3] == "ford":
            f = max(f, 2.5)
        t += d * f / speed + max(0.0, b[1] - a[1]) * 0.6
    return t

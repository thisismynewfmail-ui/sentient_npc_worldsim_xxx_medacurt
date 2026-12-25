"""Macro world, generation 4 (docs/generation4.md): the drained, wandering land of generation 2 with the relief a world 192 blocks
high has room for - ranges to a hundred and twenty blocks over the sea, high plateaus with broken edges, sea cliffs, stone towers
standing out of the jungle - and towns that lie on the land instead of flattening it (lie.py).

A subclass: whatever is not said here is generation 2's.  Pure functions of (seed, features), as before.
"""
import math

from ..core.noise import Perlin
from ..core.rng import clamp, hash64, smoothstep
from .chunk import H as TOP
from .history import SIM_NPCS
from .lie import Lie, survey, lie_of
from .worldmap import SEA, WATER, BIOMES, BIOME_ID as B
from .worldmap2 import WorldMap2


def soft_top4(h):
    """Peaks come up to the sky smoothly."""
    if h > 128.0:
        return 128.0 + 40.0 * math.tanh((h - 128.0) / 40.0)
    return h


def _squash(h):
    """(the land options' shaper clips at 120: heights go through it at two fifths over the sea, and are drawn out again)"""
    return SEA + (h - SEA) * 0.4 if h > SEA else h


def _field_rows4(seed, size, opts, gz0, gz1):
    """(worker process) As worldmap2._field_rows, of a generation-4 map."""
    wm = WorldMap4(seed, size, opts)
    cell = wm.grid_cell
    out = []
    for gz in range(gz0, gz1):
        row = []
        z = gz * cell + cell // 2
        for gx in range(wm.G):
            x = gx * cell + cell // 2
            f = wm._fields_raw(x, z)
            row.append((f, wm.base_height(x, z, f)))
        out.append(row)
    return gz0, out


class WorldMap4(WorldMap2):
    worldgen = 4
    top = TOP
    _rows_fn = staticmethod(_field_rows4)
    lakes_by_cell = False

    def __init__(self, seed, size_blocks=4096, opts=None):
        self._town_idx4 = {}
        self._lies = {}
        self._rots = None
        super().__init__(seed, size_blocks, opts)
        self.v_karst = Perlin(hash64(self.seed, "v4karst"))
        self.v_crag = Perlin(hash64(self.seed, "v4crag"))
        self.v_rot = Perlin(hash64(self.seed, "v4blight"))

    # ================================================================== the slow fields
    def _plain(self, x, z):
        """Generation 2's climate and continents - but the sea keeps nearer to the edge of the map, and there is more land."""
        if self.P is not None:
            from .landforms import fields
            return fields(self, x, z)
        W = self.size
        wx = x + self.v_warp.fbm2(x / 1100.0, z / 1100.0, 3) * 260.0
        wz = z + self.v_warp.fbm2(x / 1100.0 + 77.0, z / 1100.0 - 33.0, 3) * 260.0
        dx, dz = (wx / W - 0.5) * 2.0, (wz / W - 0.5) * 2.0
        e = (dx ** 4 + dz ** 4) ** 0.25 + self.v_cliff.fbm2(x / 520.0 + 61.0, z / 520.0 - 23.0, 3) * 0.16
        land = self.v_cont.fbm2(wx / 1500.0, wz / 1500.0, 5) * 0.62 + 0.39 - smoothstep(0.82, 1.06, e) * 1.15
        belt = 1.0 - abs(self.v_range.fbm2(wx / 1250.0 + 31.0, wz / 1250.0 - 17.0, 3))
        mm = smoothstep(0.895, 0.985, belt)
        mm *= 0.35 + 0.65 * smoothstep(-0.18, 0.2, self.v_massif.fbm2(x / 420.0 - 55.0, z / 420.0 + 91.0, 2))
        mm = max(mm, smoothstep(0.30, 0.52, self.v_massif.fbm2(x / 650.0, z / 650.0, 2)) * 0.85)
        mm *= smoothstep(0.03, 0.2, land)
        temp = clamp(z / W * 0.74 + self.v_temp.fbm2(wx / 1200.0, wz / 1200.0, 3) * 0.34 + 0.13)
        hum = clamp(0.5 + self.v_hum.fbm2(wx / 950.0 + 500.0, wz / 950.0 - 300.0, 3) * 0.84)
        blight = self.v_blight.fbm2(x / 1400.0 + 900.0, z / 1400.0 + 900.0, 3)
        hilly = clamp(0.5 + self.v_hilly.fbm2(x / 820.0, z / 820.0, 2) * 1.1)
        mesa = smoothstep(0.18, 0.42, self.v_mesa.fbm2(x / 760.0, z / 760.0, 2)) * (0.35 + 0.65 * smoothstep(0.55, 0.8, temp))
        uplift = smoothstep(0.15, 0.55, self.v_uplift.fbm2(x / 1700.0 + 300.0, z / 1700.0, 2)) * smoothstep(0.1, 0.3, land)
        return (land, mm, temp, hum, blight, hilly, mesa, uplift)

    def _fields_raw(self, x, z):
        f = self._plain(x, z)
        if self._rots is None:
            self._rots = self._where_it_fell()
        for (cx, cz, r) in self._rots:
            dx, dz = x - cx, z - cz
            if dx * dx + dz * dz < r * r * 2.2:
                d = math.sqrt(dx * dx + dz * dz) / r + self.v_rot.fbm2(x / 130.0 + 40.0, z / 130.0, 3) * 0.55
                w = smoothstep(1.12, 0.62, d) if d < 1.12 else 0.0
                if w > 0.0:
                    f = f[:4] + (max(f[4], f[4] + (0.56 - f[4]) * w),) + f[5:]
        return f

    def _where_it_fell(self):
        """No world is free of the machine blight.  Where the slow noise leaves less than a twelfth of the land to it, it has fallen
        in patches on the country it came nearest to: [(x, z, radius)]."""
        W, n = self.size, 44
        step = W / float(n)
        pts, have = [], 0
        for i in range(2, n - 2):
            for j in range(2, n - 2):
                x, z = (i + 0.5) * step, (j + 0.5) * step
                f = self._plain(x, z)
                if f[0] > 0.05:
                    have += f[4] > 0.36
                    pts.append((f[4] - f[1] * 0.5 - (0.5 if f[0] < 0.2 else 0.0), x, z))
        want = 0.085 * len(pts) * step * step - have * step * step
        r = clamp(W * 0.1, 160.0, 380.0)
        k = int(math.ceil(want / (math.pi * r * r * 0.8)))
        out = []
        for _s, x, z in sorted(pts, reverse=True):
            if len(out) >= min(60, k):
                break
            if all((x - a) ** 2 + (z - c) ** 2 > (r * 4.2) ** 2 for a, c, _r in out):
                out.append((x, z, r * (0.86 + 0.3 * ((hash64(self.seed, "rot", int(x), int(z)) % 1000) / 1000.0))))
        return out

    # ================================================================== the shape of the land
    def base_height(self, x, z, fields=None):
        f = fields if fields is not None else self.slow_fields(x, z)
        land, mm, temp, hum, blight, hilly, mesa, uplift = f
        if self.P is not None:
            from .landforms import base_height
            h = base_height(self, x, z, f, _squash)
            if h > SEA:
                h = SEA + (h - SEA) / 0.4
                # (the ordinary land of this generation is high and broken already: the country named for it is more so)
                if self.P["plateau"]:
                    h = SEA + (h - SEA) * (1.0 + 0.3 * self.P["plateau"]) + 7.0 * self.P["plateau"] * smoothstep(0.03, 0.2, land)
                if self.P["canyons"]:
                    h = SEA + (h - SEA) * (1.0 + 0.34 * self.P["canyons"])
                if h > 78.0:
                    h = 78.0 + (h - 78.0) * 1.25                  # (and stand taller, as everywhere in this generation)
            return self._more(x, z, h, f)
        det = self.v_detail.fbm2(x / 30.0, z / 30.0, 2)
        if land < 0:
            deep = smoothstep(0.0, 0.32, -land)
            h = SEA - 1.6 - deep * 38.0 + det * 1.6
            if land > -0.05:
                sk = self.v_crag.noise2(x / 27.0, z / 27.0)       # stacks and skerries before the shore
                if sk > 0.5:
                    h = max(h, SEA - 1.0 + (sk - 0.5) * 42.0 * smoothstep(-0.05, -0.008, land))
            return max(7.0, h)
        h = SEA + 0.6 + land * 19.0
        cl = self.v_cliff.noise2(x / 420.0, z / 420.0) * 0.5 + 0.5
        if cl > 0.56:
            h += smoothstep(0.56, 0.8, cl) * smoothstep(0.004, 0.016, land) * 15.0
        hillw = smoothstep(0.02, 0.22, land)
        h += self.v_hill.fbm2(x / 230.0, z / 230.0, 4) * (5.0 + 19.0 * hilly) * hillw
        kn = self.v_hill.noise2(x / 74.0 + 13.0, z / 74.0 - 5.0)
        if kn > 0.0:
            h += kn * kn * 11.0 * hilly * hillw                    # knolls and downs, rounded
        h += uplift * 24.0
        if mm > 0.002:
            r = self.v_ridge.ridged2(x / 300.0, z / 300.0, 4)
            h += mm * (12.0 + (r ** 1.6) * 92.0)
            if mm > 0.3 and r > 0.55:
                c = self.v_crag.ridged2(x / 84.0, z / 84.0, 2)     # crags and gullies on the high faces
                h += (mm - 0.3) * (r - 0.55) * (c - 0.45) * 70.0
        if mesa > 0.01 and land > 0.02:
            step = 9.0 if temp > 0.55 else 6.0
            hh = h + mesa * 14.0
            t = (hh - SEA) / step
            fl = math.floor(t)
            ht = SEA + (fl + smoothstep(0.76, 1.0, t - fl)) * step
            h = h + (ht - h) * mesa
        h += det * 2.1
        return self._more(x, z, h, f)

    def _more(self, x, z, h, f):
        """What generation 4 raises on any land: stone towers in the warm wet country, crags and sinks in the blight."""
        land, mm, temp, hum, blight, hilly, mesa, uplift = f
        if hum > 0.56 and temp > 0.46 and land > 0.06 and mm < 0.4:
            w = smoothstep(0.56, 0.66, hum) * smoothstep(0.46, 0.56, temp) * smoothstep(0.06, 0.12, land)
            w *= smoothstep(0.08, 0.34, self.v_karst.noise2(x / 610.0 + 7.0, z / 610.0 - 3.0))
            if w > 0.02:
                k = self.v_karst.noise2(x / 44.0, z / 44.0)
                if k > 0.26:
                    t = smoothstep(0.26, 0.4, k)
                    h += w * t * (20.0 + 26.0 * (self.v_karst.noise2(x / 90.0 + 50.0, z / 90.0) * 0.5 + 0.5)) + w * t * (k - 0.4) * 14.0
        if blight > 0.36:
            w = smoothstep(0.36, 0.44, blight)
            low = SEA + 8.0 + (h - SEA) * 0.3                  # long dead flats...
            c = self.v_rot.ridged2(x / 110.0, z / 110.0, 3)
            low += smoothstep(0.80, 0.97, c) * 24.0 - smoothstep(0.5, 0.68, self.v_rot.noise2(x / 38.0 + 9.0, z / 38.0)) * 6.0      # ... torn up in combs, sunk in pits
            low += self.n_misc.noise2(x / 22.0, z / 22.0) * 1.3
            h += (max(low, SEA + 0.8) - h) * w
        return min(self.top - 20.0, max(7.0, soft_top4(h)))

    def biome_from(self, h, fields, river=False, x=0.0, z=0.0):
        land, mm, temp, hum, blight, hilly, mesa, uplift = fields
        if river:
            return B["river"]
        if h >= SEA - 0.5:
            if blight > 0.36 and h < 128:
                return B["wasteland"]
            # (the snow lies higher on taller mountains; below it generation 2's table, asked as if the land stood lower)
            snow_h = 104.0 + temp * 44.0
            if h >= snow_h:
                return B["snowy_peaks"]
            if mm > 0.25 and h > 66 and self.v_volc.noise2(x / 520.0, z / 520.0) > 0.62:
                return B["volcanic"]
            t = temp - max(0.0, h - 72.0) / 130.0
            if h >= snow_h - 20.0 and mm > 0.15:
                return B["alpine_meadow"] if (hum > 0.32 and t > 0.08) else B["mountains"]
            if h >= 94 and mm > 0.3:
                return B["mountains"]
            low = min(h, SEA + (h - SEA) * 0.62)
            return super().biome_from(low if h > SEA + 6 else h, (land, mm, temp, hum, blight, hilly, mesa, uplift), False, x, z)
        return super().biome_from(h, fields, river, x, z)

    # ================================================================== the sites of towns
    def _spread(self):
        """Towns are larger, and there is more wild land between them: the density option, counted from further apart."""
        return max(-1.0, float(self.opts.get("density", 0.0) or 0.0) - 0.55)

    def town_target(self):
        opts, self.opts = self.opts, dict(self.opts, density=self._spread())
        try:
            return super().town_target()
        finally:
            self.opts = opts

    def _place_sites2(self, rng, target):
        """People build on slopes now: generation 2's choice of sites, shown a land two thirds as steep."""
        gd = self._grid_data
        base = gd["base"]
        gd["base"] = [SEA + (h - SEA) * 0.62 if h > SEA else h for h in base]
        opts, self.opts = self.opts, dict(self.opts, density=self._spread())
        try:
            super()._place_sites2(rng, target)
        finally:
            gd["base"] = base
            self.opts = opts
        self._sites_in_the_waste(rng)

    def _sites_in_the_waste(self, rng):
        """Somebody always comes back to live off what lies in the blight: a site in every patch of it that has none."""
        if self._rots is None:
            self._fields_raw(self.size / 2.0, self.size / 2.0)
        for (cx, cz, r) in self._rots:
            if any((s["x"] - cx) ** 2 + (s["z"] - cz) ** 2 < (r * 1.05) ** 2 for s in self.sites):
                if any(self._waste(s["x"], s["z"]) for s in self.sites if (s["x"] - cx) ** 2 + (s["z"] - cz) ** 2 < (r * 1.05) ** 2):
                    continue
            best = None
            for _ in range(46):
                a, q = rng.random() * math.tau, r * rng.uniform(0.0, 0.62)
                x, z = int(cx + math.cos(a) * q), int(cz + math.sin(a) * q)
                if not self._waste(x, z):
                    continue
                gap = min([math.hypot(s["x"] - x, s["z"] - z) for s in self.sites] or [9999.0])
                if gap < 176:
                    continue
                hs = [self.base_height(x + dx, z + dz) for dx in (-34, 0, 34) for dz in (-34, 0, 34)]
                if min(hs) < SEA + 2:
                    continue
                score = max(hs) - min(hs) - min(gap, 260) * 0.02
                if best is None or score < best[0]:
                    best = (score, x, z, hs[4])
            if best is not None:
                self.sites.append({"x": best[1], "z": best[2], "h": int(best[3]), "r": 40, "river": False, "coast": False, "lake": False, "enclosure": 0.0, "remote": 0.35, "waste": True})

    def _waste(self, x, z):
        f = self.slow_fields(x, z)
        h = self.base_height(x, z, f)
        return h > SEA + 1 and self.biome_from(h, f, False, x, z) == B["wasteland"]

    def rebuild_index(self):
        sites, self.sites = self.sites, []
        try:
            super().rebuild_index()                     # (rivers and roads; the towns are laid over the land afterwards: column)
        finally:
            self.sites = sites
        idx = self._town_idx4 = {}
        self._lies = {}
        for si, st in enumerate(self.sites):
            pad = st["r"] * 1.66 + 4
            for rx in range(int(st["x"] - pad) // 64, int(st["x"] + pad) // 64 + 1):
                for rz in range(int(st["z"] - pad) // 64, int(st["z"] + pad) // 64 + 1):
                    idx.setdefault((rx, rz), []).append(si)

    def natural(self, x, z):
        """The land as it was before anyone built on it: (height of the top block, level of the water over it or None)."""
        h, b, info = self._shored(x, z, None)
        w = info.get("water") if info else None
        if w is None and h < WATER:
            w = WATER
        return h, w

    def _drier(self, t, st, towns):
        """Nobody founds a town in the middle of a lake: where water takes more of its ground than a harbour wants, the town stands
        on the driest and levellest ground about, as near as may be to where it was going to."""
        r, x0, z0 = float(t["r"]), int(round(t["x"])), int(round(t["z"]))
        q = max(8, int(r / 7))
        reach = int(r * 1.5 / q)
        seen = {}

        def look(i, j):
            v = seen.get((i, j))
            if v is None:
                v = seen[(i, j)] = self.natural(x0 + i * q, z0 + j * q)
            return v
        n0 = int(r * 0.85 / q)
        spot = [(i, j) for i in range(-n0, n0 + 1) for j in range(-n0, n0 + 1) if i * i + j * j <= n0 * n0]

        def share(a, c):
            cells = [look(a + i, c + j) for i, j in spot]
            return sum(1 for h, w in cells if w is not None and w >= h) / float(len(cells)), cells
        now, _ = share(0, 0)
        port = t.get("type") == "fishing" or st.get("coast")
        if now <= (0.24 if port else 0.14):
            return
        others = [(o["x"], o["z"], o["r"]) for o in towns if o is not t]
        m = r + 40
        best = (now * 60.0, 0, 0)
        for a in range(-reach, reach + 1):
            for c in range(-reach, reach + 1):
                x, z = x0 + a * q, z0 + c * q
                if a * a + c * c > reach * reach or not (m < x < self.size - m and m < z < self.size - m):
                    continue
                if any((x - ox) ** 2 + (z - oz) ** 2 < ((r + or_) * 1.1 + 8) ** 2 for ox, oz, or_ in others):
                    continue
                w, cells = share(a, c)
                hs = sorted(h for h, v in cells)
                mid = look(a, c)
                if mid[1] is not None and mid[1] >= mid[0]:
                    continue
                sc = abs(w - (0.12 if port else 0.0)) * 60.0 + (hs[int(len(hs) * 0.95)] - hs[int(len(hs) * 0.05)]) * 0.5 + math.hypot(a, c) * q / r * 3.0
                if sc < best[0]:
                    best = (sc, a, c)
        if best[1] or best[2]:
            t["x"], t["z"] = x0 + best[1] * q, z0 + best[2] * q
            st["x"], st["z"] = t["x"], t["z"]

    # ---- room for the great (before any town has its ground)
    WANT, MUST = 168.0, 138.0                # how far a metropolis reaches from its square at the least, and where land is scarce: less does not hold its great works
    LAND = 36000.0                           # ... and how much dry ground it wants (blocks: a tenth of them for the works)
    LEAST = {"hamlet": 28.0, "camp": 28.0}   # what any other can be brought down to (else 42), and what it would sooner have (else 50)
    SOONER = {"hamlet": 32.0, "camp": 32.0, "town": 66.0, "industrial": 76.0, "city": 98.0, "fortress": 54.0}

    def _gap(self, a, c, metro):
        """How far apart two towns have to stand so that each has what it cannot do without (genesis.fit_radii4)."""
        return sum(metro if t["type"] == "metropolis" else self.LEAST.get(t["type"], 42.0) for t in (a, c)) * 1.13 + 1.0

    def make_space(self, towns):
        """A metropolis has the ground that it needs, and its great works with it (build/city4.py make_room).  Whoever was about to settle too near one settles a little
        further off; where the land does not have that, it stands a little further off itself; and where there is no room for one at all, it never grew past a city."""
        great = sorted((t for t in towns if t["type"] == "metropolis" and not t.get("destroyed")), key=lambda t: (not t.get("capital"), -float(t.get("pop", 0.0)), t["id"]))
        if not great:
            return
        rank, first = {t["id"]: k for k, t in enumerate(great)}, {t["id"]: (t["x"], t["z"]) for t in towns}
        apart = lambda a, c: math.hypot(a["x"] - c["x"], a["z"] - c["z"])                                       # noqa: E731
        self.roads = []
        self.rebuild_index()

        def put(t, x, z):
            st = self.sites[t["site"]]
            t["x"], t["z"] = st["x"], st["z"] = x, z

        def room(m, metro, wide=1):
            near = sorted((o for o in towns if o is not m and apart(m, o) < self._gap(m, o, metro)), key=lambda o: (apart(m, o), o["id"]))
            was = [(o, o["x"], o["z"]) for o in near]
            for o in near:
                s = None
                if rank.get(o["id"], 999) > rank[m["id"]]:                                  # (to where it can be the town that it is, if there is such a place)
                    s = self._spot(o, towns, metro, wide, o["type"] != "metropolis") or self._spot(o, towns, metro, wide)
                if s is None:
                    break
                put(o, *s)
            else:
                return True
            for q in was:                                    # (they stay, then, and it goes)
                put(*q)
            s = self._spot(m, towns, metro, wide)
            if s is not None:
                put(m, *s)
            return s is not None
        def land(m):
            """How much dry ground it can build on, as its neighbours leave it: in blocks."""
            r = max(self.MUST, min([184.0] + [apart(m, o) / 1.13 - (self.MUST if o["type"] == "metropolis" else self.LEAST.get(o["type"], 42.0)) for o in towns if o is not m])) * 0.9
            at = [self.natural(m["x"] + i * r / 6.0, m["z"] + j * r / 6.0) for i in range(-6, 7) for j in range(-6, 7) if i * i + j * j <= 36]
            return math.pi * r * r * sum(1 for h, w in at if w is None or w < h) / len(at)

        def better(m):
            """(an island with room for a dozen houses is no place for one, if there is another)"""
            was, x, z = land(m), m["x"], m["z"]
            for metro in (self.WANT, self.MUST):
                s = self._spot(m, towns, metro, 3)
                if s is not None:
                    put(m, *s)
                    if land(m) > was * 1.2:
                        return
                    put(m, x, z)
        for m in great:
            if land(m) < self.LAND:
                better(m)
        no = [m for m in great if not room(m, self.WANT) and not room(m, self.MUST) and not room(m, self.WANT, 3) and not room(m, self.MUST, 3)]
        for m in great:
            if m not in no and land(m) < self.LAND:
                better(m)
            if m in no or land(m) < self.LAND * 0.7:
                kinds = self.opts.get("kinds") or ()
                m["type"] = next((k for k in ("city", "town", "village") if not kinds or k in kinds), "city")
                m["sim_npcs"] = min(m.get("sim_npcs", 0), SIM_NPCS[m["type"]][1])
        for t in towns:
            x, z = first[t["id"]]
            if (t["x"] - x) ** 2 + (t["z"] - z) ** 2 > 100.0 ** 2:
                self._new_land(t)

    def _new_land(self, t):
        """What is told of a town's land and its waters, where it was not founded where it was going to be."""
        st = self.sites[t["site"]]
        near = [self._shored(t["x"] + i * 30, t["z"] + j * 30, None) for i in range(-4, 5) for j in range(-4, 5)]
        lake = bool(self.lake_cells) and any((self._lake_at(t["x"] + i * 30, t["z"] + j * 30) or (0.0,))[0] > 0.0 for i in range(-4, 5) for j in range(-4, 5))
        sea = sum(1 for h, _b, info in near if h < SEA and not (info and info.get("water") is not None)) >= 3
        river = any(info and info.get("water") is not None for _h, _b, info in near) and not lake
        dry = [b for h, b, info in near if h >= WATER and not (info and info.get("water") is not None) and b not in (B["ocean"], B["deep_ocean"], B["river"])]
        here = self._shored(t["x"], t["z"], None)[1]
        t["biome"] = BIOMES[here if here in dry or not dry else max(sorted(set(dry)), key=dry.count)]
        st.update({"coast": sea, "river": river, "lake": lake})
        t.update({"coast": sea or river or lake, "river": river, "seaside": sea})

    def _spot(self, t, towns, metro, wide=1, roomy=False):
        """The nearest good ground for a town where it has room and leaves the others theirs, or None: (x, z).  (wide: how much further afield than a day's walk;
        roomy: no less room than its kind would sooner have)"""
        st, x0, z0, big = self.sites[t["site"]], int(round(t["x"])), int(round(t["z"])), t["type"] == "metropolis"
        q, n0, reach = (22, 6, 15 * wide) if big else (10, 4, 26 * wide)
        disc = [(i, j) for i in range(-n0, n0 + 1) for j in range(-n0, n0 + 1) if i * i + j * j <= n0 * n0]
        m, seen, far = (metro if big else 42.0) + 40, {}, (reach * q + 460) ** 2
        own = self.SOONER.get(t["type"], 50.0)
        more = max(0.0, own - self.LEAST.get(t["type"], 42.0)) * 1.13 if roomy else 0.0
        others = [(o["x"], o["z"], (self._gap(t, o, metro) + more) ** 2, (metro if big else own) * 1.13 + (metro if o["type"] == "metropolis" else self.SOONER.get(o["type"], 50.0)) * 1.13)
                  for o in towns if o is not t and (o["x"] - x0) ** 2 + (o["z"] - z0) ** 2 < far]
        port, best = 0.12 if t.get("type") == "fishing" or st.get("coast") else 0.0, None

        def look(i, j):
            v = seen.get((i, j))
            if v is None:
                v = seen[(i, j)] = self.natural(x0 + i * q, z0 + j * q)
            return v
        for d, i, j in sorted((math.hypot(i, j) * q, i, j) for i in range(-reach, reach + 1) for j in range(-reach, reach + 1) if i * i + j * j <= reach * reach):
            sc = d * (0.05 if wide == 1 else 0.025)
            if best is not None and sc >= best[0]:
                break
            x, z = x0 + i * q, z0 + j * q
            if not (m < x < self.size - m and m < z < self.size - m):
                continue
            gaps = [((x - ox) ** 2 + (z - oz) ** 2, g2, w) for ox, oz, g2, w in others]
            if any(d2 < g2 for d2, g2, _w in gaps):
                continue
            h, w = look(i, j)
            if w is not None and w >= h:
                continue
            cells = [look(i + a, j + c) for a, c in disc]
            hs = sorted(h for h, _w in cells)
            wet = sum(1 for h, w in cells if w is not None and w >= h) / float(len(cells))
            sc += (15.0 if t["type"] == "fishing" and not wet else 0.0) + abs(wet - port) * (100.0 if big else 60.0) + (hs[int(len(hs) * 0.95)] - hs[int(len(hs) * 0.05)]) * 0.5
            sc += sum(0.05 * max(0.0, w - math.sqrt(d2)) for d2, _g2, w in gaps) + (8.0 if st.get("waste") and not self._waste(x, z) else 0.0)
            if sc < (50.0 + 30.0 * (wide - 1) if best is None else best[0]):
                best = (sc, x, z)
        return best and best[1:]

    def survey(self, towns, progress=None):
        """Survey the ground of every town (lie.py): kept in its record and in its site.  Before the roads are laid."""
        self.roads = []
        self.rebuild_index()
        for k, t in enumerate(towns):
            st, x, z = self.sites[t["site"]], t["x"], t["z"]
            self._drier(t, st, towns)
            if (t["x"] - x) ** 2 + (t["z"] - z) ** 2 > 100.0 ** 2:
                self._new_land(t)
            big = t["r"] >= 75
            slope = 0.15 if big else 0.2 if t["r"] >= 45 else 0.26
            if t.get("culture") in ("stone", "frost", "elder") and not big:
                slope += 0.06                               # (peoples of the mountains, whose lanes are stairs)
            rec, lvl = survey(self.natural, int(round(t["x"])), int(round(t["z"])), t["r"], slope, SEA)
            t["lie"] = st["lie"] = rec
            t["h"] = st["h"] = lvl
            if progress and k % 8 == 0:
                progress("Surveying the ground under the towns", k / max(1, len(towns)))
        self._lies = {}

    def _lie(self, ref):
        v = self._lies.get(ref)
        if v is None:
            st = self.sites[ref]
            v = self._lies[ref] = lie_of(st) if st.get("lie") else Lie(None, st.get("h", 64))
        return v

    def _lake_at(self, x, z):
        """(how far inside a lake a point lies - over 0: in the water, 0 to -0.3: its shore -, its level) or None.  The lake fills
        whole cells of the drainage grid; its shore is drawn through them in a curve."""
        lc = self.lake_cells
        cell, G = self.grid_cell, self.G
        fx, fz = x / cell - 0.5, z / cell - 0.5
        ix, iz = int(math.floor(fx)), int(math.floor(fz))
        ids = [lc.get(gz * G + gx) if 0 <= gx < G and 0 <= gz < G else None for gz in (iz, iz + 1) for gx in (ix, ix + 1)]
        lid = next((i for i in ids if i is not None), None)
        if lid is None:
            return None
        tx, tz = fx - ix, fz - iz
        a, b, c, d = (1.0 if i is not None else 0.0 for i in ids)
        v = (a * (1 - tx) + b * tx) * (1 - tz) + (c * (1 - tx) + d * tx) * tz
        v += self.v_detail.noise2(x / 13.0, z / 13.0) * 0.13 + self.v_crag.noise2(x / 31.0 - 4.0, z / 31.0) * 0.1
        return v - 0.5, self.lakes2[lid]["level"]

    def _shored(self, x, z, fields):
        """Generation 2's column (rivers, roads), its lakes with drawn shores."""
        hi, biome, info = WorldMap2.column(self, x, z, fields)
        if self.lake_cells:
            lk = self._lake_at(x, z)
            if lk is not None:
                v, L = lk
                L = int(L)
                if v > 0.0:
                    bed = int(L - 1 - min(9.0, v * 5.0 + self._lake_depth_at(x, z) * 1.7))
                    if hi < L + 7 or bed < L - 5:               # (a height standing in the lake is an island)
                        hi = min(hi, bed) if hi < L + 7 else hi
                        if hi < L:
                            info = info if info is not None else {}
                            info["water"] = L
                            info.pop("fall", None)
                            info.pop("road", None)
                            biome = B["river"]
                elif hi <= L and not (info and info.get("water") is not None):
                    hi = L + (1 if v > -0.22 else 0 if v > -0.36 else 0)
                    hi = max(hi, L + 1)
                    if biome in (B["ocean"], B["deep_ocean"]):
                        biome = B["beach"]
        return hi, biome, info

    # ================================================================== a column of the final terrain
    def column(self, x, z, fields=None):
        """As WorldMap2.column; a town's ground is its surveyed one, meeting the natural land along an irregular edge."""
        hi, biome, info = self._shored(x, z, fields)
        near = self._town_idx4.get((int(x) // 64, int(z) // 64))
        if not near:
            return hi, biome, info
        best = None
        for ref in near:
            st = self.sites[ref]
            d = math.hypot(x - st["x"], z - st["z"])
            R = st["r"]
            if d >= R * 1.6:
                continue
            reach = R * (1.36 + 0.24 * (self.n_misc.noise2(x / 37.0 + 11.0, z / 37.0 - 7.0) * 0.5 + 0.5))
            if d >= reach:
                continue
            k = smoothstep(R * 1.12, reach, d)
            if best is None or (k, d, ref) < best:
                best = (k, d, ref)
        if best is None:
            return hi, biome, info
        k, d, ref = best
        info = info if info is not None else {}
        info["site"] = ref
        info["site_k"] = k
        f = self.sites[ref].get("fill")
        if f and f[0] <= x <= f[2] and f[1] <= z <= f[3]:         # (ground made where there was water, for the great works of a metropolis: city4.make_room)
            for q in ("water", "fall", "ice", "lava"):
                info.pop(q, None)
            hi = int(math.floor(self._lie(ref).at(x, z) + 0.5))
            return hi, self.biome_from(hi, fields if fields is not None else self.slow_fields(x, z), False, x, z), info
        if info.get("water") is None and hi >= WATER:
            low = self._lie(ref).at(x, z) + 0.5
            nh = int(math.floor(low + (hi + 0.5 - low) * k))
            if nh < WATER:
                nh = WATER
            if (nh <= SEA) != (hi <= SEA) and biome in (B["beach"], B["tropical_beach"]) and nh > SEA + 2:
                biome = self.biome_from(nh, fields if fields is not None else self.slow_fields(x, z), False, x, z)
            hi = min(self.top - 6, max(2, nh))
        return hi, biome, info

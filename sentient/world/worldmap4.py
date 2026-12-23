"""Macro world, generation 4 (docs/generation4.md): the drained, wandering land of generation 2 with the relief a world 192 blocks
high has room for - ranges to a hundred and twenty blocks over the sea, high plateaus with broken edges, sea cliffs, stone towers
standing out of the jungle - and towns that lie on the land instead of flattening it (lie.py).

A subclass: whatever is not said here is generation 2's.  Pure functions of (seed, features), as before.
"""
import math

from ..core.noise import Perlin
from ..core.rng import hash64, smoothstep
from .chunk import H as TOP
from .lie import Lie, survey, lie_of
from .worldmap import SEA, WATER, BIOME_ID as B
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
        super().__init__(seed, size_blocks, opts)
        self.v_karst = Perlin(hash64(self.seed, "v4karst"))
        self.v_crag = Perlin(hash64(self.seed, "v4crag"))
        self.v_rot = Perlin(hash64(self.seed, "v4blight"))

    # ================================================================== the shape of the land
    def base_height(self, x, z, fields=None):
        f = fields if fields is not None else self.slow_fields(x, z)
        land, mm, temp, hum, blight, hilly, mesa, uplift = f
        if self.P is not None:
            from .landforms import base_height
            h = base_height(self, x, z, f, _squash)
            if h > SEA:
                h = SEA + (h - SEA) / 0.4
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
            low = h * 0.72 + (SEA + 6.0) * 0.28
            c = self.v_rot.ridged2(x / 70.0, z / 70.0, 3)
            low += smoothstep(0.62, 0.9, c) * 17.0 - smoothstep(0.42, 0.62, self.v_rot.noise2(x / 38.0 + 9.0, z / 38.0)) * 6.0
            low += self.n_misc.noise2(x / 18.0, z / 18.0) * 2.0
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

    def survey(self, towns, progress=None):
        """Survey the ground of every town (lie.py): kept in its record and in its site.  Before the roads are laid."""
        self.roads = []
        self.rebuild_index()
        for k, t in enumerate(towns):
            st = self.sites[t["site"]]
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
        if info.get("water") is None and hi >= WATER:
            low = self._lie(ref).at(x, z) + 0.5
            nh = int(math.floor(low + (hi + 0.5 - low) * k))
            if nh < WATER:
                nh = WATER
            if (nh <= SEA) != (hi <= SEA) and biome in (B["beach"], B["tropical_beach"]) and nh > SEA + 2:
                biome = self.biome_from(nh, fields if fields is not None else self.slow_fields(x, z), False, x, z)
            hi = min(self.top - 6, max(2, nh))
        return hi, biome, info

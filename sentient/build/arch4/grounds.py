"""Gardens, burial grounds, fields and camps of generation 4 (docs/generation4.md): laid out like the squares (places.py), to each
people's own idea of what grows, of where the dead belong, and of how one sleeps out of doors.

What grows in the beds are plants with a make-up of their own (tile "flower"): they can be picked, crossed and bred as any other.
Graves carry the names they were given ("graves" of the spec); one is always open.
"""
import math

from ...world import blocks as B
from ..blueprint import PH_FOUND, PH_FLOOR, PH_WALL, PH_ROOF, PH_FURNISH
from ..house_engine import N_, E_, S_, W_
from .great import KID, M, NEIGH, b, disc, rect, rim
from .places import Place, LEFT, FLOWER, WATER, TREES, dye, CLOTHS

FENCES = {"hearth": "hedge", "iron": "iron_rail", "sun": "wall", "frost": "fence", "verdant": "lattice", "aurelian": "hedge", "meridian": "low", "ashen": "bars", "stone": "wall", "neo": "lattice", "elder": "low"}


class Grounds(Place):
    def border(self, kind=None, gate=1, high=1, sides=(0, 1, 2, 3), v=None):
        """What shuts a piece of ground in: a hedge, a rail, a low wall - open at the gate."""
        kind = kind or FENCES[self.c]
        w, d, cx, bp = self.w, self.d, self.cx, self.bp
        v = self.rr.randrange(6) if v is None else v
        cells = []
        if 0 in sides:
            cells += [(x, 0, S_) for x in range(w) if abs(x - cx) > gate]
        if 2 in sides:
            cells += [(x, d - 1, N_) for x in range(w)]
        if 1 in sides:
            cells += [(w - 1, z, W_) for z in range(1, d - 1)]
        if 3 in sides:
            cells += [(0, z, E_) for z in range(1, d - 1)]
        for (x, z, f) in cells:
            if (x, z) in self.busy:
                continue
            self.busy.add((x, z))
            bp.phase = PH_WALL
            corner = x in (0, w - 1) and z in (0, d - 1)
            if kind == "hedge":
                self.put(x, 1, z, "hedge", 0, v)
            elif kind == "iron_rail":
                bp.set(x, 1, z, self.stone) if corner else self.put(x, 1, z, "iron_rail", f, self.railm)
                if corner:
                    self.put(x, 2, z, "urn_stone", 0, self.carve)
            elif kind == "lattice":
                for y in range(1, 1 + high):
                    self.put(x, y, z, "lattice", f, M["bamboo"] if self.c != "neo" else M["black_lacquer"])
            elif kind == "fence":
                bp.set(x, 1, z, B.FENCE["dark"])
            elif kind == "bars":
                bp.set(x, 1, z, b("iron_bars") if self.rr.random() < 0.8 else b("rusted_iron"))
                if self.rr.random() < 0.3:
                    bp.set(x, 2, z, b("iron_bars"))
            elif kind == "low":
                bp.set(x, 1, z, self.half)
            else:
                bp.set(x, 1, z, self.stone)
                if corner or (x + z) % 4 == 0:
                    self.put(x, 2, z, "urn_stone" if corner else "ridge_crest", f if not corner else 0, self.carve if corner else None) if corner else bp.set(x, 2, z, self.half)

    def gateway(self, roof=None, post=None):
        """Posts and a lintel over the way in (a lychgate, a moon gate, two horns)."""
        cx, bp = self.cx, self.bp
        bp.phase = PH_WALL
        c = self.c
        for sx in (-1, 1):
            x = cx + sx * 2
            self.busy.add((x, 0))
            for y in range(1, 4):
                if c in ("neo",):
                    bp.set(x, y, 0, b("lacquer_red"))
                elif c in ("aurelian", "sun", "stone", "elder", "iron", "meridian"):
                    bp.set(x, y, 0, self.stone)
                elif c == "ashen":
                    self.put(x, y, 0, "spine_pillar", 0)
                else:
                    bp.set(x, y, 0, B.LOG["dark"] if c == "frost" else B.LOG["oak"])
        bp.phase = PH_ROOF
        if c in ("hearth", "frost", "verdant"):
            mat = roof or (b("thatch") if self.tier < 2 or c == "verdant" else B.ROOF["shingle"])
            st = {b("thatch"): B.STAIRS["thatch"], B.ROOF["shingle"]: B.STAIRS["shingle"]}.get(mat, self.steps)
            for x in range(cx - 3, cx + 4):
                bp.set(x, 4, 0, st, S_)
                bp.set(x, 4, 1, st, N_)
            for x in range(cx - 1, cx + 2):
                pass
            for sx in (-1, 1):                                                                # (its back posts stand inside the wall)
                if (cx + sx * 2, 1) not in self.busy and self.inside((cx + sx * 2, 1)):
                    self.busy.add((cx + sx * 2, 1))
                    for y in range(1, 4):
                        bp.set(cx + sx * 2, y, 1, B.LOG["dark"] if c == "frost" else B.LOG["oak"])
        else:
            m = {"neo": b("lacquer_red"), "ashen": b("rusted_iron")}.get(c, self.stone)
            for x in range(cx - 2, cx + 3):
                bp.set(x, 4, 0, m)
            if c == "neo":
                for x in range(cx - 3, cx + 4):
                    bp.set(x, 5, 0, b("planks_dark"))
            else:
                self.put(cx, 5, 0, "pinnacle" if c != "ashen" else "vane", 0, self.carve)
                for sx in (-1, 1):
                    self.put(cx + sx * 2, 5, 0, "urn_stone", 0, self.carve)
        bp.phase = PH_FURNISH
        self.put(cx, 3, 0, "lantern_eave", 0, dye("red") if c == "neo" else 0) if c not in ("ashen", "meridian") else None

    def open_air(self, name, kind_room=None):
        """The way in, the room it counts as."""
        seen = self.settle()
        bp = self.bp
        bp.anchor("door", self.cx, 1, 0, face=N_, outside=(self.cx, 1, -1), inside=(self.cx, 1, 1), main=True, open_air=True)
        bp.room(name, 0, 0, self.w - 1, self.d - 1, 1, "public", floor=0)
        self.door_x = self.cx
        self.door_at = (self.cx, 1, 0)
        return seen

    # ================================================================================================ gardens
    def _b_garden(self):
        self.need = [(self.cx, 1)]
        self.left_stations = []
        side = min(self.w, self.d)
        getattr(self, "_g_" + {"hearth": "physic", "iron": "glasshouse", "sun": "channels", "frost": "winter", "verdant": "jungle", "aurelian": "parterre", "meridian": "pocket", "ashen": "scrap", "stone": "rock",
                               "neo": "raked", "elder": "star"}[self.c])()
        seen = self.open_air("garden")
        self.bp.anchor("garden", 0, 1, 0, x1=self.w - 1, z1=self.d - 1)
        g = min(seen or {(self.cx, 1)}, key=lambda q: (q[0] - self.cx) ** 2 + (q[1] - self.cz) ** 2)
        self.bp.anchor("gather", g[0], 1, g[1]) if side >= 15 else None

    def beds(self, n=2, gap=1, hedge=None, inset=1, share=0.86, top=0):
        """The ground cut into beds by its paths; a hue to each."""
        w, d, cx = self.w, self.d, self.cx
        xs = [(inset, cx - 1 - (gap - 1) // 2 - 1 + (gap == 1)), (cx + 1 + (gap - 1) // 2, w - 1 - inset)]
        z0, z1 = inset + 1, d - 1 - inset - top
        step = max(3, (z1 - z0 + 1 - (n - 1)) // n)
        out = []
        for (a, e) in xs:
            for i in range(n):
                c = z0 + i * (step + 1)
                g = min(z1, c + step - 1) if i < n - 1 else z1
                if e - a >= 1 and g - c >= 1:
                    cells = rect(a, c, e, g)
                    if hedge is not None and e - a >= 3 and g - c >= 3:
                        edge = set(rim(cells))
                        if self.bed(cells - edge, share, [self.rr.randrange(64), self.rr.randrange(64)]):
                            self.hedge(sorted(edge), hedge)
                    else:
                        self.bed(cells, share, [self.rr.randrange(64)])
                    out.append(cells)
        return out

    def _g_physic(self):
        """Herbs against everything, bees, a dial to tell when to pick them."""
        self.lay(lambda x, z: b("path") if self.tier < 3 else b("brick_pavers"))
        self.border("hedge" if self.tier >= 2 else "fence")
        self.gateway()
        cx, cz = self.cx, self.cz
        self.piece(cx, cz, "sundial" if self.tier >= 2 else "well_head", N_)
        for (x, z) in ((1, self.d - 2), (self.w - 2, self.d - 2)):
            if self.can([(x, z)]):
                self.take([(x, z)])
                self.bp.phase = PH_FURNISH
                self.bp.set(x, 1, z, b("beehive"))
        self.piece(cx, self.d - 2, "bench", N_)
        if self.w >= 11 and self.d >= 11:
            for (x, z) in self.pairs([(2, self.d - 4)]):
                self.tree(x, z, 1, b("grass"), 5)
        self.beds(2 if self.d < 13 else 3, top=2, inset=2)

    def _g_glasshouse(self):
        """Iron and glass over things that would die outside."""
        self.lay(lambda x, z: b("gravel") if self.tier < 2 else b("brick_pavers"))
        self.border("iron_rail")
        self.gateway()
        w, d, cx, bp = self.w, self.d, self.cx, self.bp
        z0 = max(4, d - 7)
        x0, x1 = max(1, cx - 4), min(w - 2, cx + 4)
        cells = rect(x0, z0, x1, d - 2)
        if x1 - x0 >= 5 and d - 2 - z0 >= 4 and not any(c in self.busy for c in cells) and d >= 10:
            shell = rim(cells)
            self.busy |= set(shell) - {(cx, z0)}
            self.need += [(cx, z0), (cx, z0 + 1), (cx, z0 - 1)]
            frame = b("steel_frame") if self.tech > 0.7 else b("oxidized_copper")
            glass = b("glass_teal")
            bp.phase = PH_WALL
            for (x, z) in shell:
                corner = x in (x0, x1) and z in (z0, d - 2)
                for y in range(1, 4):
                    bp.set(x, y, z, (frame if corner or y == 3 and False else self.wall if y == 1 else glass) if (x, z) != (cx, z0) or y == 3 else 0)
            bp.phase = PH_ROOF
            k = 0
            while x0 + k <= x1 - k:
                for z in range(z0, d - 1):
                    for x in (x0 + k, x1 - k):
                        rib = z in (z0, d - 2) or (z - z0) % 3 == 0
                        bp.set(x, 4 + k, z, frame if rib else glass)
                        if k and rib:
                            bp.set(x, 3 + k, z, frame)
                    if z in (z0, d - 2):
                        for x in range(x0 + k + 1, x1 - k):
                            bp.set(x, 4 + k, z, glass)
                k += 1
            for (x, z) in sorted(cells - set(shell)):
                if x in (x0 + 1, x1 - 1) and (x, z) != (cx, z0 + 1):
                    if self.can([(x, z)]):
                        self.take([(x, z)])
                        bp.phase = PH_FURNISH
                        self.put(x, 1, z, ("tall_plant", "flower_tub", "plant", "broadleaf")[(x + z) % 4], 0, None if (x + z) % 4 in (0, 2) else self.rr.randrange(8))
            self.piece(cx, d - 3, "bench", N_)
            self.put(cx, 3 + (x1 - x0) // 2, z0 + 2, "pendant", 0) if False else None
            bp.anchor("door", cx, 1, z0, face=N_, outside=(cx, 1, z0 - 1), inside=(cx, 1, z0 + 1), open_air=True)
        self.beds(1 if z0 < 9 else 2, inset=2, top=d - z0)
        for (x, z, f) in ((1, 2, E_), (w - 2, 2, W_)):
            self.piece(x, z, "bench", f)

    def _g_channels(self):
        """Four waters, four gardens: it is how the other place is said to look."""
        cx, cz, w, d = self.cx, self.cz, self.w, self.d
        tile = b("mosaic_tiles") if self.tier >= 2 else b("sandstone_bricks")
        self.lay(lambda x, z: tile if abs(x - cx) <= 2 or abs(z - cz) <= 2 or x in (0, 1, w - 2, w - 1) or z in (0, 1, d - 2, d - 1) else b("sandstone_bricks"))
        self.border("wall")
        self.gateway()
        if w >= 11 and d >= 11:
            run = {(x, cz) for x in range(3, w - 3)} | {(cx, z) for z in range(4, d - 3)}
            run |= disc(cx, cz, 1.0)
            if self.can(run - {(cx, 1)}, [(1, cz), (w - 2, cz)]):
                self.take(run)
                for (x, z) in run:
                    self.bp.phase = PH_FOUND
                    self.bp.set(x, -1, z, tile)
                    self.bp.set(x, 0, z, WATER)
                self.jet(cx, cz, 0, 1)
                self.bp.anchor("water_source", cx, 0, 4, stand=(cx, 1, 3), natural=True)
        else:
            self.piece(cx, cz, "bird_bath", N_)
        for (x, z, _f) in self.quads(max(2, cx - 2), max(2, cz - 2)):
            self.tree(x, z, 0, b("grass"))
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            cells = rect(*sorted((cx + sx * 2, cx + sx * (cx - 3))), 0, 0) if False else {(x, z) for x in range(2, w - 2) for z in range(2, d - 2) if (x - cx) * sx >= 2 and (z - cz) * sz >= 2}
            self.bed(cells, 0.8, [self.rr.randrange(64), self.rr.randrange(64)])
        self.piece(cx + 2, d - 2, "bench", N_) if w >= 9 else None

    def _g_winter(self):
        """What stays green, and what is warm."""
        self.lay(lambda x, z: b("gravel") if abs(x - self.cx) <= 1 or z >= self.d - 3 else b("podzol"))
        self.border("fence")
        self.gateway()
        cx, cz, w, d = self.cx, self.cz, self.w, self.d
        self.piece(cx, d - 2, "bench", N_)
        self.piece(cx + 2 if w >= 9 else 1, d - 3, "fire_bowl", N_)
        self.piece(cx - 2 if w >= 9 else w - 2, d - 3, "rune_stone", N_)
        for i, (x, z) in enumerate([(x, z) for z in range(2, d - 4, 3) for x in (1 + (z // 3) % 2, w - 2 - (z // 3) % 2, 4, w - 5)]):
            if abs(x - cx) >= 2 and self.can([(x, z)]):
                if i % 4 == 0:
                    self.tree(x, z, 0, b("podzol"), 6)
                elif i % 4 == 3:
                    self.piece(x, z, "topiary", 0, (1, 4, 9)[i % 3])
                else:
                    self.take([(x, z)])
                    self.bp.phase = PH_FURNISH
                    self.bp.set(x, 1, z, b("berry_bush") if i % 2 else b("fern"))
        self.beds(2 if d < 14 else 3, inset=1, top=4, share=0.55)

    def _g_jungle(self):
        """Let it."""
        cx, cz, w, d, rr = self.cx, self.cz, self.w, self.d, self.rr
        ph = rr.random() * 6.0
        way = {(int(round(cx + math.sin(z * 0.55 + ph) * min(2.4, w / 5.0) * min(1.0, z / 3.0))), z) for z in range(0, d - 1)}
        way |= {(x + 1, z) for (x, z) in way}
        self.lay(lambda x, z: b("planks_jungle") if (x, z) in way else b("moss_block") if rr.random() < 0.7 else b("podzol"))
        self.border("lattice")
        self.gateway()
        self.need += [c for c in way if self.inside(c) and c not in self.busy and 1 <= c[1] < d - 1]
        self.pool({c for c in disc(cx + (3 if w >= 11 else 2), cz + 1, 1.8 if w >= 11 else 1.0) if c not in way}, curb=False, floor=b("mud"), lily=0.3)
        for (x, z) in ((2, 3), (w - 3, 4), (2, d - 4), (w - 3, d - 3)):
            if (x, z) not in way:
                self.tree(x, z, rr.randrange(3), b("moss_block"), 5 + rr.randrange(2))
        end = max(way, key=lambda c: c[1])
        self.piece(end[0] - 1 if self.inside((end[0] - 1, end[1])) else end[0], min(d - 2, end[1] + 1), "bench", N_)
        cells = [(x, z) for x in range(1, w - 1) for z in range(1, d - 1) if (x, z) not in way and (x, z) not in self.busy]
        rr.shuffle(cells)
        half = len(cells) // 3
        self.bed(cells[:half], 1.0, [rr.randrange(64), rr.randrange(64), rr.randrange(64)], b("moss_block"))
        for c in cells[half:]:
            if rr.random() < 0.6 and self.can([c]):
                self.take([c])
                self.bp.phase = PH_FURNISH
                k = rr.random()
                if k < 0.5:
                    self.put(c[0], 1, c[1], ("broadleaf", "agave", "toadstools")[rr.randrange(3)], 0, rr.randrange(16))
                else:
                    self.bp.set(c[0], 1, c[1], b("fern"))

    def _g_parterre(self):
        """Nature, corrected."""
        cx, cz, w, d = self.cx, self.cz, self.w, self.d
        self.lay(lambda x, z: b("gravel") if self.tier < 3 else b("limestone"))
        self.border("hedge", v=0)
        self.gateway()
        big = w >= 13 and d >= 13
        if big and self.pool(disc(cx, cz, 1.7)):
            self.jet(cx, cz, 0, 1)
        else:
            self.statue(cx, cz, h=1, f=N_, text="Flora, or somebody's wife") if d >= 9 else None
        self.beds(2 if d < 17 else 3, gap=3 if w >= 11 else 1, hedge=self.rr.randrange(6), inset=2 if w >= 9 else 1)
        for (x, z, f) in self.quads(cx - 1, cz - 1):
            self.piece(x, z, "topiary", f, (1, 2, 3, 4)[self.rr.randrange(4)])
        for (x, z) in self.pairs([(cx - 1, d - 2), (1, cz)]):
            self.piece(x, z, "bench", N_ if z == d - 2 else E_ if x < cx else W_)

    def _g_pocket(self):
        """The council's grass."""
        cx, cz, w, d = self.cx, self.cz, self.w, self.d
        big = min(w, d) >= 19
        walk = lambda x, z: abs(x - cx) <= 1 or big and abs(z - cz) <= 1 or big and abs(math.hypot(x - cx, z - cz) - 6) < 1          # noqa: E731
        self.lay(lambda x, z: self.pv[1 if self.tier >= 2 else 0] if walk(x, z) or z < 2 else b("grass"))
        self.border("low")
        self.need += [(cx, z) for z in range(2, d - 2, 3)]
        if big:
            if self.pool(disc(cx, cz, 2.4)):
                self.jet(cx, cz, 0, 1)
            self.sculpture(cx - min(9, cx - 3), cz - min(6, cz - 3))
            self.cafe(cx + min(8, cx - 3), cz - min(6, cz - 3))
            for i, (x, z, _f) in enumerate(self.quads(max(6, cx - 3), max(6, cz - 3)) + self.quads(max(5, cx // 2 + 1), max(5, cz // 2 + 2))):
                self.tree(x, z, i, b("grass"), 6, big=True)
        else:
            self.tree(2 if w >= 9 else 1, cz + 1, 0, b("grass"), 6, big=w >= 11)
            self.tree(w - 3 if w >= 9 else w - 2, d - 3, 2, b("grass"), 5)
        for k in range(3 if w >= 11 else 1):
            self.piece(w - 3 - k, 3, "swing", S_)
        for (x, z, f) in ((1, 3, E_), (1, 5, E_), (w - 2, d - 5, W_), (cx - 2, d - 2, N_)):
            self.seat(x, z, f)
        self.piece(cx + 2, 2, "litter_bin")
        self.light(cx - 2, 2, S_)
        self.light(cx + 2, d - 2, N_)
        self.bed(rect(cx + 2, d - 4, min(w - 2, cx + 4), d - 3) if w >= 9 else [(w - 2, d - 2)], 1.0)
        self.bed(rect(max(1, cx - 4), 3, cx - 2, 4) if w >= 9 else [(1, d - 2)], 1.0)

    def _g_scrap(self):
        """Somebody is trying."""
        cx, cz, w, d, rr = self.cx, self.cz, self.w, self.d, self.rr
        self.lay(lambda x, z: self.pv[1] if abs(x - cx) <= 1 and rr.random() < 0.6 else b("coarse_dirt") if rr.random() < 0.6 else self.pv[0])
        self.border("bars")
        self.gateway()
        self.piece(cx + 2 if w >= 9 else 1, 2, "water_butt", S_)
        self.piece(cx, d - 2, "scarecrow", N_)
        self.piece(1 if w < 9 else 2, d - 3, "camp_seat", N_) if w >= 7 else None
        for z in range(3, d - 3, 3):
            for (x0, x1) in ((1, cx - 2), (cx + 2, w - 2)):
                if x1 - x0 >= 0:
                    self.bed(rect(x0, z, x1, z), 0.55, [rr.randrange(64)], b("mud") if "mud" in B.BY_NAME else b("coarse_dirt"))
        for _ in range(max(2, w * d // 30)):
            c = (rr.randrange(1, w - 1), rr.randrange(2, d - 1))
            if self.can([c]):
                self.take([c])
                self.bp.phase = PH_FURNISH
                self.put(c[0], 1, c[1], ("wire_reed", "rib_fern", "thistle", "lamp_bulb")[rr.randrange(4)], 0, rr.randrange(16))
        if rr.random() < 0.6:
            self.piece(*self.near(2, cz), "husk_pod", rr.randrange(4))

    def _g_rock(self):
        """It grew by itself, over nine hundred years.  They sweep it."""
        cx, cz, w, d, rr = self.cx, self.cz, self.w, self.d, self.rr
        self.lay(lambda x, z: b("polished_granite") if abs(x - cx) <= 1 else b("gravel") if rr.random() < 0.6 else b("stone"))
        self.border("wall")
        self.gateway()
        for (x, z, _f) in self.quads(max(2, cx - 2), max(2, cz - 3)):
            c = {q for q in disc(x, z, 1.3 if w >= 11 else 0.9)}
            if self.can(c):
                self.take(c)
                self.bp.phase = PH_WALL
                for (q, p) in c:
                    h = 1 + (1 if (q, p) == (x, z) else 0) + (rr.random() < 0.3)
                    for y in range(1, h + 1):
                        self.bp.set(q, y, p, b("basalt") if (q + p) % 2 else b("stone"))
                    self.bp.phase = PH_FURNISH
                    if rr.random() < 0.5:
                        self.put(q, h + 1, p, "crystal_cluster", 0, rr.randrange(16))
                    else:
                        self.bp.set(q, h + 1, p, b("glow_mushroom"))
                    self.bp.phase = PH_WALL
        self.piece(cx, d - 2, "bench", N_)
        self.piece(cx - 2 if w >= 9 else 1, cz, "rune_stone", E_)
        self.piece(cx + 2 if w >= 9 else w - 2, cz, "bird_bath", W_)
        self.beds(2, inset=2 if w >= 11 else 1, share=0.7, top=2)

    def _g_raked(self):
        """Fifteen stones.  From wherever one sits there are fourteen."""
        cx, cz, w, d, rr = self.cx, self.cz, self.w, self.d, self.rr
        sand, line = b("sand"), b("gravel")
        stones = []
        for _ in range(3 + w * d // 45):
            stones.append((rr.randrange(2, w - 2), rr.randrange(3, d - 2), 1 + rr.random() * 0.8))

        def at(x, z):
            if abs(x - cx) <= 1 and z < 3 or x in (0, w - 1) or z in (0, 1, d - 1):
                return b("planks_dark") if z <= 1 or self.tier >= 3 else b("sidewalk")
            q = min(math.hypot(x - sx, z - sz) - r for sx, sz, r in stones)
            return b("moss_block") if q < 0.5 else (line if int(q * 1.0 + 0.5) % 2 else sand) if q < 2.6 else sand if z % 2 else line
        self.lay(at)
        self.border("lattice")
        self.gateway()
        for (x, z, r) in stones:
            if self.can([(x, z)]):
                self.take([(x, z)])
                self.bp.phase = PH_WALL
                self.bp.set(x, 1, z, b("stone") if rr.random() < 0.5 else b("mossy_cobblestone"))
                if r > 1.4:
                    self.bp.set(x, 2, z, b("slab_stone") if rr.random() < 0.5 else b("stone"))
        self.tree(1 if w < 9 else 2, d - 3, 1, b("moss_block"), 5)
        self.tree(w - 2 if w < 9 else w - 3, 3 if d >= 11 else d - 3, 0, b("moss_block"), 5)
        self.light(w - 2, d - 2, W_, up=1)
        self.light(1, 2, E_, up=1)
        self.piece(cx, d - 2, "bench", N_)
        if w >= 13 and d >= 13:                                                               # a stream and a red bridge over it
            z0 = cz
            run = [(x, z0 + int(round(math.sin(x * 0.6)))) for x in range(1, w - 1)]
            wet = {c for (x, z) in run for c in ((x, z), (x, z + 1))} - {(cx + k, z) for k in (-1, 0, 1) for z in range(d)}
            if self.can(wet):
                self.take(wet)
                for (x, z) in wet:
                    self.bp.phase = PH_FOUND
                    self.bp.set(x, -1, z, b("gravel"))
                    self.bp.set(x, 0, z, WATER)
                self.bp.phase = PH_WALL
                for z in (z0 - 1, z0, z0 + 1, z0 + 2):
                    for k in (-1, 1):
                        if self.can([(cx + k, z)]):
                            self.take([(cx + k, z)])
                            self.put(cx + k, 1, z, "iron_rail", E_ if k < 0 else W_, M["lacquer"])
                    self.bp.set(cx, 0, z, b("lacquer_red"))
        self.bed([c for c in rect(1, d - 2, cx - 2, d - 2)], 1.0) if w >= 9 else self.bed([(1, d - 2)], 1.0)
        self.bed([c for c in rect(cx + 2, 2, w - 2, 2)], 1.0) if w >= 9 else self.bed([(w - 2, 2)], 1.0)

    def _g_star(self):
        """Laid out after something overhead, a long time ago."""
        cx, cz, w, d, rr = self.cx, self.cz, self.w, self.d, self.rr
        pts = 8
        R = min(cx, cz)

        def arm(x, z):
            a = (math.atan2(z - cz, x - cx) / math.tau * pts) % 1.0
            return min(a, 1.0 - a) * math.tau / pts * math.hypot(x - cx, z - cz)
        self.lay(lambda x, z: self.pv[0] if arm(x, z) < 0.7 or math.hypot(x - cx, z - cz) < 2.3 or abs(x - cx) <= 1 or x in (0, w - 1) or z in (0, d - 1) else b("grass"))
        self.border("low")
        mid = [(cx, cz)]
        if self.can(mid):
            self.take(mid)
            self.bp.phase = PH_WALL
            self.bp.set(cx, 1, cz, self.wall)
            self.bp.phase = PH_FURNISH
            self.put(cx, 2, cz, "crystal_cluster", 0, 2)
        for i in range(pts):
            a = (i + 0.5) / pts * math.tau
            r = R - 1.4
            x, z = int(round(cx + math.cos(a) * r)), int(round(cz + math.sin(a) * r))
            if i % 2 and w >= 11:
                self.tree(x, z, 0, b("grass"), 5)
            else:
                self.piece(x, z, "rune_stone" if w >= 11 else "topiary", 0, None if w >= 11 else 4)
        for i in range(pts):
            a = (i + 0.5) / pts * math.tau
            cells = {(x, z) for x in range(1, w - 1) for z in range(1, d - 1) if arm(x, z) >= 0.9 and math.hypot(x - cx, z - cz) >= 2.4
                     and abs(math.atan2(math.sin(math.atan2(z - cz, x - cx) - a), math.cos(math.atan2(z - cz, x - cx) - a))) < math.pi / pts}
            self.bed(cells, 0.85, [(i * 8 + rr.randrange(4)) % 64])
        self.piece(cx + 2, d - 2, "bench", N_)
        self.piece(cx - 2, d - 2, "bench", N_)

    # ================================================================================================ burial grounds
    def _b_graveyard(self):
        self.need = [(self.cx, 1)]
        self.left_stations = []
        c, w, d, cx, rr, bp = self.c, self.w, self.d, self.cx, self.rr, self.bp
        names = list(self.spec.get("graves") or [])
        self._names = names
        ground = {"sun": "sand", "aurelian": "gravel", "meridian": "grass", "ashen": "ash", "stone": "gravel", "neo": "moss_block", "elder": "ancient_bricks_mossy", "frost": "podzol", "verdant": "moss_block"}.get(c, "grass")
        path = {"hearth": "gravel", "iron": "cobble_road", "sun": "sandstone_bricks", "frost": "gravel", "verdant": "path", "aurelian": "limestone_bricks", "meridian": "sidewalk", "ashen": "metal_plate", "stone": "polished_granite",
                "neo": "stone_bricks", "elder": "ancient_tiles"}[c]
        self.lay(lambda x, z: b(path) if abs(x - cx) < 1 and z < d - 1 or z == 1 else b(ground) if rr.random() < 0.8 else b("coarse_dirt") if c not in ("elder", "aurelian") else b(path))
        self.border({"hearth": "wall" if self.tier >= 2 else "fence", "iron": "iron_rail", "verdant": "lattice", "ashen": "bars", "neo": "wall", "aurelian": "wall", "meridian": "hedge", "elder": "low"}.get(c), gate=1)
        self.gateway()
        self.need += [(cx, z) for z in range(1, d - 3)]
        back = 2
        if c in ("neo", "meridian", "stone", "aurelian") or w >= 13 and c in ("iron",):          # a wall of ashes along the back
            back = 3
            for x in range(1, w - 1):
                if self.can([(x, d - 2)]):
                    self.take([(x, d - 2)])
                    bp.phase = PH_FURNISH
                    for y in (1, 2, 3) if w >= 9 else (1, 2):
                        self.put(x, y, d - 2, "niche_wall", N_)
            if c == "neo":
                self.piece(cx, d - 4, "house_shrine", N_, front=True)
        elif w >= 11 and d >= 11 and c in ("hearth", "frost", "sun", "ashen"):
            back = self.vault(d)
        # the rows
        for z in range(3, d - back, 3 if c not in ("neo",) else 2):
            for x in range(1 if w < 9 else 2, w - 1, 2):
                if abs(x - cx) < 1 or (x, z) in self.busy or (x, z - 1) in self.busy:
                    continue
                if rr.random() < 0.88:
                    self.grave(x, z)
        self.open_grave()
        # what stands among them
        for (x, z) in self.pairs([(1, d - 1 - back)] + ([(1, 2)] if c not in ("hearth", "verdant", "iron", "neo", "aurelian") or w >= 17 else [])):
            if self.w >= 9:
                k = rr.random()
                if c == "ashen":
                    self.piece(x, z, ("husk_pod", "part_heap", "spine_pillar")[rr.randrange(3)], 0)
                elif k < 0.5 or c in ("hearth", "verdant"):
                    self.tree(x, z, 1 if c != "hearth" else 0, b("grass"), 5)
                else:
                    self.piece(x, z, "topiary" if c in ("aurelian", "meridian", "sun") else "rune_stone" if c in ("frost", "elder", "stone") else "bird_bath", 0, 1 if c in ("aurelian", "meridian", "sun") else None)
        for (x, z) in ((cx - 1, 2), (cx + 1, d - back - 1)):
            self.light(x, z, S_, up=1 if c in ("neo", "frost", "hearth") else 2)
        self.piece(cx + 1, 2, "bench", W_)
        self.open_air("graveyard")
        bp.anchor("haunt", cx, 1, self.cz)
        self.extra["graves"] = len([a for a in bp.anchors if a["kind"] == "grave"])

    def grave(self, x, z):
        """A stone with a name on it, and the ground before it still a little high."""
        bp, c, rr = self.bp, self.c, self.rr
        if not self.can([(x, z)], [(x, z - 1)]):
            return False
        text = self._names.pop(0) if self._names else "Here lies one forgotten"
        self.take([(x, z)], [(x, z - 1)])
        bp.phase = PH_FURNISH
        if c == "sun" and rr.random() < 0.4:                                                  # (a little white dome)
            bp.set(x, 1, z, b("plaster_white"))
            self.put(x, 2, z, "finial", 0, M["whitewash"])
        elif c in ("elder", "aurelian") and rr.random() < 0.35:
            bp.set(x, 1, z, self.stone)
            self.put(x, 2, z, "bust" if c == "aurelian" else "crystal_cluster", N_, None if c == "aurelian" else rr.randrange(16))
        else:
            self.put(x, 1, z, "grave", N_)
        bp.tile(x, 1, z, {"type": "grave", "text": text})
        bp.anchor("grave", x, 1, z, text=text, stand=(x, 1, z - 1))
        if c not in ("neo", "meridian", "elder", "stone") and (x, z - 1) not in self.busy:
            bp.phase = PH_FLOOR
            bp.set(x, 0, z - 1, b("coarse_dirt") if c != "sun" else b("sand"))
            if rr.random() < 0.5:
                bp.phase = PH_FURNISH
                bp.set(x, 1, z - 1, b("leaf_litter") if c not in ("sun", "ashen") else b("pebbles"))
        elif rr.random() < 0.3:
            bp.phase = PH_FURNISH
            bp.set(x, 1, z - 1, FLOWER, rr.randrange(64))
        return True

    def open_grave(self):
        """One is always ready."""
        d, w, bp, rr = self.d, self.w, self.bp, self.rr
        if self.c in ("neo", "elder") or w < 9:
            return
        for (x, z) in sorted(((x, z) for x in range(2, w - 2) for z in range(3, d - 3)), key=lambda c: -c[1] + rr.random()):
            hole = [(x, z), (x, z + 1)]
            if abs(x - self.cx) < 1 or not self.can(hole + [(x + 1, z)]):
                continue
            self.take(hole + [(x + 1, z)])
            bp.phase = PH_FOUND
            for (q, p) in hole:
                bp.set(q, -1, p, b("coarse_dirt"))
                for (ex, ez) in NEIGH:
                    if (q + ex, p + ez) not in hole:
                        bp.set(q + ex, -1, p + ez, b("dirt"))
                bp.set(q, 0, p, 0)
            bp.phase = PH_FURNISH
            self.put(x, 0, z, "coffin", N_, None)
            self.put(x, 0, z + 1, "coffin", N_, None)
            bp.set(x + 1, 1, z, b("coarse_dirt"))
            if self.can([(x + 1, z + 1)]):
                self.take([(x + 1, z + 1)])
                bp.set(x + 1, 1, z + 1, b("step_coarse_dirt"))
            return

    def vault(self, d):
        """A house for those who could pay for one."""
        cx, bp, w = self.cx, self.bp, self.w
        z0 = d - 6
        cells = rect(cx - 2, z0, cx + 2, d - 2)
        if any(c in self.busy for c in cells):
            return 2
        shell = rim(cells)
        self.busy |= set(shell) - {(cx, z0)}
        self.need += [(cx, z0 - 1), (cx, z0), (cx, z0 + 1)]
        bp.phase = PH_WALL
        for (x, z) in shell:
            for y in range(1, 4):
                bp.set(x, y, z, 0 if (x, z) == (cx, z0) and y < 3 else self.stone if x in (cx - 2, cx + 2) and z in (z0, d - 2) else self.wall)
        for (x, z) in cells:
            bp.set(x, 0, z, self.pv[2])
        if self.c == "sun":
            bp.phase = PH_ROOF
            for c in cells:
                bp.set(c[0], 4, c[1], self.stone)
            self.cupola(cx, d - 4, 5, b("plaster_white"))
        else:
            self.hip(cx - 3, z0 - 1, cx + 3, d - 1, 4, B.ROOF["slate"] if self.c != "ashen" else B.ROOF["tin"], deck=True)
        bp.phase = PH_FURNISH
        inner = [(cx - 1, d - 4), (cx + 1, d - 4)]
        for (x, z) in inner:
            if self.can([(x, z), (x, z + 1)]):
                self.take([(x, z), (x, z + 1)])
                self.put(x, 1, z, "coffin", N_)
                self.put(x, 1, z + 1, "coffin", N_)
        self.put(cx, 3, d - 4, "pendant", 0) if bp.blocks.get((cx, 4, d - 4), (0,))[0] else None
        self.put(cx, 1, d - 3, "candle_stand", 0) if (cx, d - 3) not in self.busy else None
        self.busy.add((cx, d - 3))
        bp.anchor("door", cx, 1, z0, face=N_, outside=(cx, 1, z0 - 1), inside=(cx, 1, z0 + 1), open_air=True)
        bp.room("crypt", cx - 1, z0 + 1, cx + 1, d - 3, 1, "public", floor=0)
        return 7

    # ================================================================================================ fields
    def _b_field(self):
        """Rows, water between them, and somebody to watch it at night."""
        bp, w, d, rr, cx = self.bp, self.w, self.d, self.rr, self.cx
        crop = self.spec.get("crop", "wheat")
        cid = B.CROPS.get(crop, B.CROPS["wheat"])
        bp.phase = PH_FLOOR
        bp.air(0, 1, 0, w - 1, 3, d - 1)
        lane = b("path")
        for x in range(w):
            for z in range(d):
                if x in (0, w - 1) or z in (0, d - 1):
                    bp.set(x, 0, z, lane if z == 0 or abs(x - cx) <= 1 and z == d - 1 else b("grass"))
                elif z == 1:
                    bp.set(x, 0, z, lane)
                elif (z - 2) % 5 == 2:
                    bp.set(x, 0, z, WATER if x != cx else b("planks_oak"))
                    bp.set(x, -1, z, b("clay"))
                    if x == 1:
                        bp.anchor("irrigation", x, 0, z)
                elif x == cx:
                    bp.set(x, 0, z, lane)
                else:
                    bp.set(x, 0, z, b("farmland"))
                    bp.set(x, 1, z, cid, min(7, max(0, int(rr.random() * 8))))
        bp.phase = PH_WALL
        kind = {"hearth": "fence", "iron": "fence", "sun": "wall", "verdant": "lattice", "frost": "fence", "aurelian": "hedge", "meridian": "rail", "ashen": "bars", "stone": "wall", "neo": "fence", "elder": "low"}[self.c]
        for (x, z, f) in [(x, d - 1, N_) for x in range(w)] + [(0, z, E_) for z in range(1, d - 1)] + [(w - 1, z, W_) for z in range(1, d - 1)] + [(x, 0, S_) for x in range(w) if abs(x - cx) > 1]:
            self.busy.add((x, z))
            if kind == "hedge":
                self.put(x, 1, z, "hedge", 0, 4)
            elif kind == "lattice":
                self.put(x, 1, z, "lattice", f, M["bamboo"])
            elif kind == "bars":
                bp.set(x, 1, z, b("iron_bars") if (x + z) % 5 else b("rusted_iron"))
            elif kind == "wall":
                bp.set(x, 1, z, self.half if (x + z) % 5 else self.stone)
            elif kind == "low":
                bp.set(x, 1, z, self.half)
            elif kind == "rail":
                self.put(x, 1, z, "iron_rail", f, M["steel"])
            else:
                bp.set(x, 1, z, B.FENCE["oak"] if self.c != "frost" else B.FENCE["dark"])
        bp.phase = PH_FURNISH
        spots = [(x, z) for x in range(2, w - 2) for z in range(3, d - 2) if bp.get(x, 0, z) == b("farmland") and x != cx]
        if spots:
            x, z = min(spots, key=lambda c: (c[0] - w * 0.68) ** 2 + (c[1] - d * 0.55) ** 2)
            self.put(x, 1, z, "scarecrow", N_)
            bp.set(x, 0, z, b("coarse_dirt"))
        for (x, k) in ((1, "water_butt"), (w - 2, "handcart"), (w - 3, "sacks")):
            if abs(x - cx) > 1 and w >= 9:
                self.put(x, 1, 1, k, S_ if False else N_, rr.randrange(5) if k == "handcart" else None)
                if k == "water_butt":
                    bp.anchor("water_source", x, 1, 1, face=N_, block=KID[k], stand=(x + 1, 1, 1))
        if w >= 11:
            bp.set(2, 1, 1, 0)
        bp.anchor("field", 1, 1, 2, x1=w - 2, z1=d - 2, crop=crop)
        bp.anchor("door", cx, 1, 0, face=N_, outside=(cx, 1, -1), inside=(cx, 1, 1), main=True, open_air=True)
        bp.room("field", 1, 1, w - 2, d - 2, 1, "public", floor=0)
        self.door_x, self.door_at = cx, (cx, 1, 0)
        self.extra["crop"] = crop

    # ================================================================================================ camps
    def _b_camp(self):
        """Four tents and a pot."""
        bp, w, d, cx, cz, rr = self.bp, self.w, self.d, self.cx, self.cz, self.rr
        self.need = [(cx, 1)]
        self.left_stations = []
        self.lay(lambda x, z: b("coarse_dirt") if rr.random() < 0.6 else b("path") if math.hypot(x - cx, z - cz) < 4 else b("gravel") if rr.random() < 0.3 else b("grass"))
        self.piece(cx, cz, "camp_tripod", N_)
        for a in [a for a in bp.anchors if a["kind"] == "stove"]:
            bp.anchor("hearth", *a["pos"], block=KID["camp_tripod"], stand=a.get("stand"))
        cloth = {"ashen": ("roof_tin", "wool_brown", "rusted_iron"), "sun": ("wool_yellow", "wool_orange", "wool_white"), "frost": ("wool_brown", "wool_gray", "wool_white"), "verdant": ("thatch", "wool_green")}.get(self.c, ("wool_brown", "wool_white", "wool_gray"))
        n = 0
        for (tx, tz, f) in ((1, 1, S_), (w - 6, 1, S_), (1, d - 6, N_), (w - 6, d - 6, N_)):
            if tx < 0 or tz < 0 or tz + 4 >= d or tx + 4 >= w:
                continue
            n += self.tent(tx, tz, b(cloth[rr.randrange(len(cloth))]), n)
        for (x, z, f) in ((cx - 2, cz, E_), (cx + 2, cz, W_), (cx, cz + 2, N_)):
            self.seat(x, z, f)
        for i, k in enumerate(("crate", "sacks", "hide_rack", "water_butt", "cask")):
            a = i * 1.257 + 0.6
            self.piece(*self.near(int(round(cx + math.cos(a) * 4)), int(round(cz + math.sin(a) * 4)), 3), k, N_)
        for (x, z) in self.pairs([(0, 0), (0, d - 1)]):
            self.light(x, z, 0, up=2)
        seen = self.settle()
        doors = [a for a in bp.anchors if a["kind"] == "door"]
        if doors:
            doors[0]["main"] = True
        else:
            bp.anchor("door", cx, 1, 0, face=N_, outside=(cx, 1, -1), inside=(cx, 1, 1), main=True, open_air=True)
        bp.room("camp", 0, 0, w - 1, d - 1, 1, "public", floor=0)
        first = next(a for a in bp.anchors if a["kind"] == "door")
        self.door_x, self.door_at = first["pos"][0], first["pos"]
        assert seen is not None

    def tent(self, tx, tz, mat, n):
        """A ridge tent, five by five, its mouth to the middle of the camp."""
        bp = self.bp
        cells = rect(tx, tz, tx + 4, tz + 4)
        side = E_ if tx < self.cx else W_
        ex = tx + 4 if side == E_ else tx
        out = (ex + (1 if side == E_ else -1), tz + 2)
        if any(c in self.busy for c in cells) or not self.inside(out):
            return 0
        walls = {(x, z) for (x, z) in cells if z in (tz, tz + 4) or x == (tx if side == E_ else tx + 4)}
        if not self.can(cells, [out]):
            return 0
        self.take(cells, [out])
        bp.phase = PH_WALL
        for i in range(3):
            for x in range(tx, tx + 5):
                bp.set(x, 1 + i, tz + i, mat)
                bp.set(x, 1 + i, tz + 4 - i, mat)
        back = tx if side == E_ else tx + 4
        for z in range(tz + 1, tz + 4):
            bp.set(back, 1, z, mat)
        bp.set(back, 2, tz + 2, mat)
        bp.phase = PH_FURNISH
        s = 1 if side == E_ else -1
        bx, bz = back + s, tz + 2
        f = W_ if side == E_ else E_
        bp.set(bx, 1, bz, B.BED["straw"], f | 4)
        bp.set(bx + s, 1, bz, B.BED["straw"], f)
        bp.anchor("bed", bx, 1, bz, face=f, foot=(bx + s, 1, bz), stand=(bx + 2 * s, 1, bz), room="tent", slot=n)
        self.beds_placed += 1
        for (z, k) in ((tz + 1, "sacks"), (tz + 3, "basket")):
            self.put(bx + s, 1, z, k, side)
        bp.anchor("door", ex, 1, tz + 2, face=side, outside=(out[0], 1, out[1]), inside=(ex - s, 1, tz + 2), main=False, open_air=True)
        return 1


assert LEFT and TREES and CLOTHS

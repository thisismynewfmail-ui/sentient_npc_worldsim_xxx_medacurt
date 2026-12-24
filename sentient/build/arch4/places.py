"""The open places of generation 4 (docs/generation4.md): squares first of all - the middle of every town and village - then gardens,
burial grounds, and what stands alone: mills, lights on the point, market halls, mines, fields, camps.

A square is a plan of its people's own: how it is paved, what stands in the middle of it, where one sits, what is sold there and
what it remembers.  Every people has several, and each is laid out to the size of the ground it gets.  Whatever is put down asks
first whether everybody can still get everywhere (Place.can); validate.check walks the finished work as it does every building.
"""
import math
import random

from ...world import blocks as B, kit as K
from ..blueprint import PH_FOUND, PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_FURNISH
from ..house_engine import N_, E_, S_, W_
from .great import Great, Limb, KID, M, NEIGH, b, chamfer, disc, rect, rim

D = K.DYE_ID
WATER = b("water")
FLOWER = b("flower")
LEFT = ((-1, 0), (0, -1), (1, 0), (0, 1))                       # the way to a piece's left by the way it faces

# how each people paves its squares: the ground, the second colour, the lines, what is precious - poor towns and rich ones
PAVE = {
    "hearth": (("cobblestone", "path", "stone_bricks", "cobble_road"), ("cobble_road", "brick_pavers", "stone_bricks", "limestone_bricks")),
    "iron": (("dirty_bricks", "cobble_road", "stone_bricks", "metal_plate"), ("brick_pavers", "cobble_road", "stone_bricks", "polished_granite")),
    "sun": (("sandstone", "coarse_dirt", "sandstone_bricks", "terracotta_orange"), ("sandstone_bricks", "terracotta_cream", "terracotta_orange", "mosaic_tiles")),
    "frost": (("cobblestone", "planks_dark", "stone_bricks", "planks_pine"), ("stone_bricks", "planks_dark", "basalt_bricks", "polished_granite")),
    "verdant": (("moss_block", "path", "mossy_cobblestone", "planks_jungle"), ("mossy_cobblestone", "moss_block", "planks_jungle", "green_tiles")),
    "aurelian": (("cobblestone", "limestone", "limestone_bricks", "terracotta"), ("limestone", "marble_tiles", "limestone_bricks", "mosaic_tiles")),
    "meridian": (("sidewalk", "concrete_gray", "concrete_stained", "brick_pavers"), ("sidewalk", "terrazzo", "concrete_gray", "white_composite")),
    "ashen": (("cracked_earth", "metal_plate", "rusted_iron", "metal_grate"), ("metal_plate", "cracked_earth", "rusted_iron", "metal_grate")),
    "stone": (("cobblestone", "stone_bricks", "basalt_bricks", "polished_granite"), ("stone_bricks", "basalt_bricks", "polished_granite", "copper_block")),
    "neo": (("sidewalk", "concrete_stained", "concrete_dark", "brick_pavers"), ("concrete_dark", "sidewalk", "white_composite", "neon_cyan")),
    "elder": (("ancient_bricks", "ancient_bricks_mossy", "ancient_tiles", "ancient_trim"), ("ancient_tiles", "marble_tiles", "ancient_trim", "rune_lamp")),
}
# the stone of its basins and steps: (cube, half step, the kit's material)
STONE = {"hearth": ("limestone_bricks", "step_limestone_bricks", "limestone"), "iron": ("stone_bricks", "step_stone_bricks", "limestone"), "sun": ("sandstone_bricks", "step_sandstone_bricks", "sandstone"),
         "frost": ("stone_bricks", "step_stone_bricks", "greystone"), "verdant": ("mossy_cobblestone", "step_mossy_cobblestone", "mossy"), "aurelian": ("marble", "step_marble_tiles", "marble"),
         "meridian": ("concrete_white", "slab_concrete", "concrete"), "ashen": ("rusted_iron", "step_metal_plate", "rust"), "stone": ("polished_granite", "step_polished_granite", "granite"),
         "neo": ("concrete_dark", "slab_composite", "dark_concrete"), "elder": ("ancient_bricks", "step_ancient_tiles", "ancient")}
POST = {"hearth": "oak", "iron": "cast_iron", "sun": "cedar", "frost": "pine", "verdant": "bamboo", "aurelian": "white_paint", "meridian": "steel", "ashen": "rust", "stone": "granite", "neo": "black_lacquer", "elder": "ancient"}
RAILS = {"hearth": "oak", "iron": "cast_iron", "sun": "brass", "frost": "pine", "verdant": "bamboo", "aurelian": "cast_iron", "meridian": "steel", "ashen": "rust", "stone": "cast_iron", "neo": "black_lacquer", "elder": "gold"}
CLOTHS = {"hearth": ("red_stripe", "green_stripe", "blue_stripe", "yellow_stripe"), "iron": ("green_stripe", "red_stripe", "black_stripe"), "sun": ("yellow_stripe", "red_stripe", "blue_stripe", "brown_stripe"),
          "frost": ("blue_stripe", "brown_stripe", "red_stripe"), "verdant": ("green_stripe", "yellow_stripe", "brown_stripe"), "aurelian": ("red_stripe", "yellow_stripe", "blue_stripe"),
          "meridian": ("blue_stripe", "red_stripe", "green_stripe", "yellow_stripe"), "ashen": ("brown_stripe", "black_stripe"), "stone": ("red_stripe", "brown_stripe", "yellow_stripe"),
          "neo": ("red_stripe", "black_stripe", "blue_stripe"), "elder": ("green_stripe", "blue_stripe", "yellow_stripe")}
# (log, leaves) of the trees it plants, its best first
TREES = {"hearth": (("oak", "oak"), ("maple", "maple"), ("birch", "birch"), ("oak", "autumn")), "iron": (("birch", "birch"), ("oak", "oak")), "sun": (("palm", "palm"), ("acacia", "acacia")),
         "frost": (("pine", "spruce"), ("birch", "birch")), "verdant": (("jungle", "jungle"), ("cherry", "blossom"), ("jungle", "willow")), "aurelian": (("cherry", "blossom"), ("oak", "oak"), ("acacia", "acacia")),
         "meridian": (("oak", "oak"), ("maple", "maple"), ("cherry", "blossom")), "ashen": (("dead", None),), "stone": (("pine", "pine"), ("dark", "dark")), "neo": (("cherry", "blossom"), ("maple", "maple"), ("cherry", "blossom")),
         "elder": (("cherry", "golden"), ("birch", "golden"), ("cherry", "blossom"))}
OLD = ("ancient", "medieval", "renaissance")


def dye(name, default="red"):
    return D.get(name, D.get(default, 0))


STAIR_OF = {B.ROOF[k]: B.STAIRS[k] for k in B.ROOF if k in B.STAIRS}
STAIR_OF.update({b("roof_kawara"): b("stairs_kawara"), b("roof_copper"): b("stairs_copper"), b("thatch"): B.STAIRS["thatch"], b("roof_terracotta"): B.STAIRS["terracotta"], b("oxidized_copper"): b("stairs_copper")})


class _Work:
    """What the engines ask of an archetype, for works that are none."""
    public, inn_beds, stations, tags, role, store = True, 0, (), ("place",), "place", None

    def __init__(self, kind, builder):
        self.id, self.kind, self.builder = kind, kind, builder

    def default_residents(self):
        return 0


class Place(Great):
    def __init__(self, spec, builder):
        from ..structures.style import style_for
        super().__init__(spec, _Work(spec["kind"], builder), style_for(spec.get("culture", "hearth")))
        c = self.cult if self.cult in PAVE else "hearth"
        self.c = c
        self.cx, self.cz = self.w // 2, self.d // 2
        self.v = K.variant(c, self.tier)
        self.pv = [b(q) for q in PAVE[c][0 if self.tier < 2 else 1]]
        st = STONE[c]
        self.stone, self.half, self.carve = b(st[0]), b(st[1]), M[st[2]]
        self.postm, self.railm = M[POST[c]], M[RAILS[c]]
        self.busy, self.need = set(), []
        self.start = (self.cx, 0)
        self.ceil = b({"sun": "planks_acacia", "verdant": "planks_jungle", "frost": "planks_pine", "ashen": "metal_plate", "meridian": "concrete_white", "neo": "planks_dark", "elder": "marble_tiles", "iron": "planks_dark"}.get(c, "planks_oak"))
        self.old = self.spec.get("era") in OLD or self.tech < 0.45
        self.modern = self.tech >= 0.62 and not self.old
        self.cold = bool(self.spec.get("androids"))                 # (a town that has androids, and what comes of that)
        self.left_stations = []

    # ================================================================================================ the ground plan
    def inside(self, c):
        return 0 <= c[0] < self.w and 0 <= c[1] < self.d

    def flood(self, taken=()):
        """Where one can still walk to from the way in, if these cells were taken up as well."""
        no = self.busy
        if self.start in no or self.start in taken:
            return set()
        seen, todo = {self.start}, [self.start]
        while todo:
            x, z = todo.pop()
            for dx, dz in NEIGH:
                c = (x + dx, z + dz)
                if c not in seen and c not in no and c not in taken and 0 <= c[0] < self.w and 0 <= c[1] < self.d:
                    seen.add(c)
                    todo.append(c)
        return seen

    def can(self, cells, need=()):
        """May something stand on these cells - free ground, and nobody shut off from anything by it?"""
        cells = set(cells)
        if any(c in self.busy or not self.inside(c) for c in cells) or self.start in cells or any(n in cells for n in self.need):
            return False
        if any(c in cells or c in self.busy for c in need):
            return False
        seen = self.flood(cells)
        return all(n in seen for n in self.need) and all(n in seen for n in need)

    def take(self, cells, need=()):
        self.busy |= set(cells)
        self.need += list(need)

    def lay(self, pattern=None):
        """The ground of the whole lot: pattern(x, z) -> which of the four pavings (or a block)."""
        bp = self.bp
        bp.phase = PH_FOUND
        bp.air(0, 1, 0, self.w - 1, 6, self.d - 1)
        for x in range(self.w):
            for z in range(self.d):
                q = pattern(x, z) if pattern else 0
                bp.set(x, 0, z, self.pv[q] if q < 4 else q)

    # patterns ------------------------------------------------------------------------------------------------
    def p_rings(self, spokes=8, step=4.0):
        cx, cz = self.cx, self.cz

        def at(x, z):
            r = math.hypot(x - cx, z - cz)
            if abs(r / step - round(r / step)) * step < 0.52 and r > 1.4:
                return 2
            if spokes and r > step:
                a = math.atan2(z - cz, x - cx) / math.tau * spokes
                if abs(a - round(a)) * math.tau / spokes * r < 0.6:
                    return 2
            return int(r / step) % 2
        return at

    def p_star(self, points=8):
        cx, cz = self.cx, self.cz
        R = min(self.w, self.d) / 2.0

        def at(x, z):
            r = math.hypot(x - cx, z - cz)
            a = abs(((math.atan2(z - cz, x - cx) / math.tau * points) % 1.0) - 0.5) * 2.0          # (1 on a point's axis, 0 between)
            k = R * (0.42 + 0.5 * a)
            if x in (0, self.w - 1) or z in (0, self.d - 1):
                return 2
            return 3 if r < 1.5 else 2 if abs(r - k) < 0.8 else 1 if r < k else 0
        return at

    def p_check(self, n=4):
        ox, oz = self.cx % (n + 1), self.cz % (n + 1)
        return lambda x, z: 2 if (x - ox) % (n + 1) == 0 or (z - oz) % (n + 1) == 0 else ((x - ox) // (n + 1) + (z - oz) // (n + 1)) % 2

    def p_waves(self, amp=1.7, length=9.0, gap=4):
        return lambda x, z: 1 if int(math.floor((z + math.sin(x / length * math.tau) * amp) / gap)) % 2 else 0

    def p_cross(self, half=1):
        cx, cz = self.cx, self.cz

        def at(x, z):
            if x in (0, self.w - 1) or z in (0, self.d - 1):
                return 2
            a, c = abs(x - cx), abs(z - cz)
            if a == half + 1 and c > half or c == half + 1 and a > half:
                return 2
            return 1 if a <= half or c <= half else 0
        return at

    def p_diamond(self, n=6):
        return lambda x, z: 2 if (x + z) % n == 0 or (x - z) % n == 0 else ((x + z) // n + (x - z) // n) % 2

    def p_glow(self, at, every=6):
        """Lines of light set in another pattern."""
        neon = (b("neon_cyan"), b("neon_pink"), b("neon_purple") if "neon_purple" in B.BY_NAME else b("neon_pink"), b("neon_amber"))[self.rr.randrange(4)]

        def q(x, z):
            v = at(x, z)
            return neon if v == 2 and (x + z) % 2 == 0 and (x % every == 0 or z % every == 0) else v if v != 3 else 1
        return q

    def p_wild(self, at, grass=None, share=0.12):
        """Something growing through it."""
        g = grass or b("grass")
        return lambda x, z: g if self.rr.random() < share else at(x, z)

    # ================================================================================================ things
    def put(self, x, y, z, kind, f=0, v=None):
        d = K.BY_KIND[kind]
        if v is None:
            v = self.v if d["vt"] == "style" else self.carve if d["vt"] == "mat" else 0
        self.bp.set(x, y, z, KID[kind], K.meta(f, v))

    def piece(self, x, z, kind, f=0, v=None, front=False, up=1, on=None, text=None, force=False):
        """A thing on the ground, with whatever anchor its use wants.  front: somebody stands before it; on: the block under it."""
        d = K.BY_KIND[kind]
        dx, dz = NEIGH[f]
        st = (x + dx, z + dz)
        need = [st] if front or d["furniture"] in ("seat", "water_source", "stove") else []
        if not force and not self.can([(x, z)], need):
            return False
        self.bp.phase = PH_FURNISH
        if on is not None:
            self.bp.set(x, 0, z, on)
        for q in range(up):
            self.put(x, 1 + q, z, kind, f, v)
        if text:
            self.bp.tile(x, 1, z, {"type": "statue", "text": text})
        self.take([(x, z)], need)
        a = {"seat": "seat", "water_source": "water_source", "storage": "storage", "fireplace": "hearth", "stove": "stove", "trough": "trough", "training": "training"}.get(d["furniture"])
        if a and (d["furniture"] != "fireplace" or not kind.endswith("_off")):
            self.bp.anchor(a, x, 1, z, face=f, block=KID[kind], **({"stand": (st[0], 1, st[1])} if self.inside(st) and st not in self.busy else {}))
        return True

    def light(self, x, z, f=0, up=3):
        return self.piece(x, z, "street_light", f, up=up)

    def pairs(self, pts):
        """Points and their mirrors across the axis of the square."""
        out = []
        for (x, z) in pts:
            for q in ((x, z), (2 * self.cx - x, z)):
                if q not in out and self.inside(q):
                    out.append(q)
        return out

    def quads(self, dx, dz):
        """The four points this far from the middle, the way each looks back to it along the longer way."""
        out = []
        for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            c = (self.cx + sx * dx, self.cz + sz * dz)
            if self.inside(c) and c not in [q[:2] for q in out]:
                out.append((c[0], c[1], (S_ if sz < 0 else N_) if dz >= dx else (E_ if sx < 0 else W_)))
        return out

    def tree(self, x, z, n=0, pit=None, h=None, big=False):
        """A tree of the people's, in a square of earth."""
        if not self.can([(x, z)]):
            return False
        bp, r = self.bp, self.rr
        log, leaf = TREES[self.c][n % len(TREES[self.c])]
        bp.phase = PH_FURNISH
        bp.set(x, 0, z, pit if pit is not None else b("dirt"))
        self.take([(x, z)])
        h = h or r.randint(5, 6)
        if log == "palm":
            h += 2
        for q in range(1, h + 1):
            bp.set(x, q, z, B.LOG[log] if log in B.LOG else b("log_" + log))
        if leaf is None:
            for (dx, dz) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if r.random() < 0.7:
                    bp.set(x + dx, h - r.randint(0, 1), z + dz, b("log_dead"), 1 if dx else 2)
            return True
        lv = B.LEAVES[leaf] if leaf in B.LEAVES else b("leaves_" + leaf)
        if log == "palm":                                                                     # (as they grow in the wild: a trunk that leans, fronds over and down)
            from ...world import flora
            for y in range(1, h + 1):
                bp.blocks.pop((x, y, z), None)
                bp.set(x, y, z, 0)
            for (dx, dy, dz, blk, meta) in flora.palm3(r, 0.8 if min(self.w, self.d) < 15 else 1.0):
                c = (x + dx, 1 + dy, z + dz)
                if (dy >= 3 or dx == dz == 0) and not bp.blocks.get(c, (0,))[0] and -4 <= c[0] < self.w + 4 and -4 <= c[2] < self.d + 4:
                    bp.set(c[0], c[1], c[2], blk, meta)
            return True
        R = 2.5 + (0.8 if big else 0.0) + r.random() * 0.5
        cone = leaf in ("spruce", "pine")
        for y in range(3 if cone else h - 2, h + (3 if cone else 3)):
            t = (y - (h - 2)) / 4.0
            rad = R * (1.02 - (y - 3) / float(h + 0.4)) if cone else R * math.sqrt(max(0.0, 1.0 - (t * 1.7 - 0.72) ** 2))
            for dx in range(-4, 5):
                for dz in range(-4, 5):
                    q = math.hypot(dx, dz)
                    if q <= rad and (q < rad - 0.9 or r.random() < 0.82):
                        self.leaf(x + dx, y, z + dz, lv)
        return True

    def leaf(self, x, y, z, lv):
        if y >= 4 and self.bp.blocks.get((x, y, z), (0,))[0] == 0 and -3 <= x < self.w + 3 and -3 <= z < self.d + 3:
            self.bp.set(x, y, z, lv)

    def bed(self, cells, share=0.86, hue=None, soil=None, edge=None):
        """Flowers in the ground: each a plant of its own (they can be picked, crossed and bred)."""
        cells = [c for c in cells if self.inside(c) and c not in self.busy and c not in self.need]
        if not cells or not self.can(cells):
            return False
        bp, r = self.bp, self.rr
        hues = hue if hue is not None else [r.randrange(64)]
        genes = self.spec.get("flowers") or []
        self.take(cells)
        for i, (x, z) in enumerate(sorted(cells)):
            bp.phase = PH_FLOOR
            bp.set(x, 0, z, soil or b("grass"))
            bp.phase = PH_FURNISH
            if r.random() < share:
                bp.set(x, 1, z, FLOWER, (hues[r.randrange(len(hues))] + r.randrange(5)) % 64)
                bp.tile(x, 1, z, {"type": "flower", "genome": genes[i % len(genes)] if genes else None})
        return True

    def hedge(self, cells, v=None):
        v = self.rr.randrange(6) if v is None else v
        n = 0
        for c in cells:
            if self.can([c]):
                self.take([c])
                self.bp.phase = PH_FURNISH
                self.put(c[0], 1, c[1], "hedge", 0, v)
                n += 1
        return n

    def pool(self, cells, curb=True, deep=1, floor=None, lily=0.0):
        """Water let into the ground, a kerb of half steps round it."""
        cells = {c for c in cells if 0 < c[0] < self.w - 1 and 0 < c[1] < self.d - 1 and c not in self.busy}
        edge = {(x + dx, z + dz) for (x, z) in cells for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - cells if curb else set()
        edge = {c for c in edge if self.inside(c)}
        if not cells or not self.can(cells | edge):
            return False
        bp = self.bp
        self.take(cells | edge)
        for (x, z) in cells:
            bp.phase = PH_FOUND
            bp.set(x, -deep, z, floor or self.pv[3] if floor or B.LIGHT[self.pv[3]] == 0 else self.stone)
            for y in range(1 - deep, 1):
                bp.set(x, y, z, WATER)
        for (x, z) in {(x + dx, z + dz) for (x, z) in cells for dx, dz in NEIGH} - cells:
            for y in range(1 - deep, 0):
                bp.set(x, y, z, self.stone)
        bp.phase = PH_FURNISH
        for (x, z) in edge:
            bp.set(x, 0, z, self.stone)
            bp.set(x, 1, z, self.half)
        for (x, z) in sorted(cells):
            if lily and self.rr.random() < lily:
                bp.set(x, 1, z, b("lily_pad"))
        # where one drinks: a side the most people pass
        for (dx, dz, f) in ((0, -1, S_), (0, 1, N_), (1, 0, W_), (-1, 0, E_)):
            side = [c for c in edge if (c[0] - dx, c[1] - dz) in cells and self.inside((c[0] + dx, c[1] + dz)) and (c[0] + dx, c[1] + dz) not in self.busy]
            if side:
                c = min(side, key=lambda q: abs(q[0] - self.cx) + abs(q[1] - self.cz) * 0.5)
                bp.anchor("water_source", c[0], 1, c[1], face=f, stand=(c[0] + dx, 1, c[1] + dz), natural=True)
                self.need.append((c[0] + dx, c[1] + dz))
                break
        return True

    def jet(self, x, z, y=0, up=1, v=None):
        """A spout standing in the water, on a drum of stone."""
        self.bp.phase = PH_FURNISH
        for q in range(up):
            self.bp.set(x, y + q, z, self.stone)
        self.put(x, y + up, z, "fountain_jet", 0, v)

    # ------------------------------------------------------------------------------------------------ the market
    def stall(self, x, z, f, st=None, wide=True, colour=None, goods=None):
        """A stall whose counter stands at (x, z) and looks to f: posts, a striped canopy, goods left and right, room to serve."""
        bp = self.bp
        dx, dz = NEIGH[f]
        lx, lz = LEFT[f]
        at = lambda a, k: (x + lx * a - dx * k, z + lz * a - dz * k)                     # noqa: E731  (a to the left, k back from the front)
        half, deep = (2, 3) if wide else (1, 2)
        front, vend = at(0, -1), at(0, 1)
        posts = [at(-half, 0), at(half, 0), at(-half, deep - 1), at(half, deep - 1)] if wide else [at(-half, 0), at(half, 0)]
        bins = [at(-1, 0), at(1, 0)] if wide else []
        back = [at(-1, deep - 1)] if wide else []
        cells = [(x, z)] + posts + bins + back
        roof = [at(a, k) for a in range(-half, half + 1) for k in range(deep)]
        if not all(self.inside(c) for c in roof + [front]) or any(c in self.busy for c in roof) or not self.can(cells, [front, vend]):
            return False
        self.take(cells, [front, vend])
        bp.phase = PH_FURNISH
        c = dye(colour or CLOTHS[self.c][self.rr.randrange(len(CLOTHS[self.c]))])
        for p in posts:
            for y in (1, 2, 3):
                self.put(p[0], y, p[1], "post", 0, self.postm)
        for q in roof:
            if self.c == "ashen" and self.tier < 3:
                bp.set(q[0], 4, q[1], b("roof_tin") if (q[0] + q[1]) % 3 else b("rusted_iron"))
            elif self.c == "verdant" and self.tier < 3:
                pass
            else:
                self.put(q[0], 4, q[1], "canopy", 0, c)
        if self.c == "verdant" and self.tier < 3:                                             # (a roof of thatch on its posts)
            xs, zs = [q[0] for q in roof], [q[1] for q in roof]
            self.hip(min(xs) - 1, min(zs) - 1, max(xs) + 1, max(zs) + 1, 4, b("thatch"), tip=False, deck=False)
            bp.phase = PH_FURNISH
        if st:
            sid = B.STATIONS[st]
            bp.set(x, 1, z, sid, f)
            bp.tile(x, 1, z, {"type": "station", "station": st, "tier": 1, "owner": None, "inv": []})
            bp.anchor("station", x, 1, z, face=f, block=sid, station=st, stand=(vend[0], 1, vend[1]), customer=(front[0], 1, front[1]), stall=True)
        else:
            self.put(x, 1, z, "goods_bin", f, goods[0] if goods else self.rr.randrange(len(K.GOODS)))
        g = goods or [K.GOODS.index(q) for q in {"grocer_stall": ("vegetables", "fruit"), "florist_bench": ("flowers", "flowers"), "fishmonger_table": ("fish", "fish"), "butcher_block": ("meat", "meat"),
                                                 "general_counter": ("pots", "cloth"), "pawn_counter": ("tools", "pots"), "gunsmith_bench": ("tools", "tools"), "cheese_press": ("cheese", "cheese")}.get(st, ("bread", "fruit")) if q in K.GOODS] or [0, 1]
        for i, q in enumerate(bins):
            self.put(q[0], 1, q[1], "goods_bin", f, g[i % len(g)])
        for i, q in enumerate(back):
            self.put(q[0], 1, q[1], ("crate", "cask", "sacks", "basket")[self.rr.randrange(4)], f)
        if wide and self.c in ("neo", "sun"):
            for a in (-1, 1):
                q = at(a, 0)
                self.put(q[0], 3, q[1], "lantern_eave", f, dye("red") if self.c == "neo" else dye("orange", "yellow"))
        if wide and self.rr.random() < 0.7:
            q = at((-1, 1)[self.rr.randrange(2)], 1)
            if K.BY_KIND["hanging_goods"] and (bp.blocks.get((q[0], 4, q[1])) or (0,))[0]:
                self.put(q[0], 3, q[1], "hanging_goods", f, g[0])
        return True

    def market(self, spots, more=0):
        """The stalls the town asked for, at the first of these places that will have them; then a few more for show."""
        todo = list(self.left_stations)
        for (x, z, f) in spots:
            if not todo and more <= 0:
                break
            st = todo[0] if todo else None
            if self.stall(x, z, f, st) or self.stall(x, z, f, st, wide=False):
                if todo:
                    todo.pop(0)
                else:
                    more -= 1
        self.left_stations = todo

    def market_anywhere(self):
        """Whatever has no place yet: along the edges, anywhere it fits."""
        todo = list(self.left_stations)
        for wide in (True, False):
            for inset in (1, 2, 3, 4):
                for x in list(range(2, self.w - 2)):
                    for (z, f) in ((inset + (2 if wide else 1), S_), (self.d - 1 - inset - (2 if wide else 1), N_)):
                        if todo and self.stall(x, z, f, todo[0], wide=wide):
                            todo.pop(0)
                for z in range(3, self.d - 3):
                    for (x, f) in ((inset + (2 if wide else 1), E_), (self.w - 1 - inset - (2 if wide else 1), W_)):
                        if todo and self.stall(x, z, f, todo[0], wide=wide):
                            todo.pop(0)
        for z in list(range(1, self.d - 1)):                                                  # (no room for a roof: the bare counter)
            for x in range(1, self.w - 1):
                for f in (S_, N_, E_, W_):
                    dx, dz = NEIGH[f]
                    front, vend = (x + dx, z + dz), (x - dx, z - dz)
                    if todo and self.inside(front) and self.inside(vend) and self.can([(x, z)], [front, vend]):
                        st = todo.pop(0)
                        self.take([(x, z)], [front, vend])
                        self.bp.phase = PH_FURNISH
                        self.bp.set(x, 1, z, B.STATIONS[st], f)
                        self.bp.tile(x, 1, z, {"type": "station", "station": st, "tier": 1, "owner": None, "inv": []})
                        self.bp.anchor("station", x, 1, z, face=f, block=B.STATIONS[st], station=st, stand=(vend[0], 1, vend[1]), customer=(front[0], 1, front[1]), stall=True)
        self.left_stations = todo

    def edge_spots(self, gap=7, inset=3):
        """Places for stalls along the sides, looking inward, the middle of each side left open."""
        out = []
        for x in range(inset + 1, self.w - inset - 1, gap):
            if abs(x - self.cx) > 3:
                out += [(x, inset, S_), (x, self.d - 1 - inset, N_)]
        for z in range(inset + 5, self.d - inset - 5, gap):
            if abs(z - self.cz) > 2:
                out += [(inset, z, E_), (self.w - 1 - inset, z, W_)]
        return out

    def dressing(self, lamps=9, seats=True, bins=True, trees=0):
        """What every square has: lights along its edges, somewhere to sit, a board with the news, a signpost at the way in."""
        w, d, cx, cz = self.w, self.d, self.cx, self.cz
        for (x, z) in self.pairs([(1, 1), (1, d - 2)] + [(q, 1) for q in range(1 + lamps, cx - 1, lamps)] + [(q, d - 2) for q in range(1 + lamps, cx - 1, lamps)] + [(1, q) for q in range(1 + lamps, d - 3, lamps)]):
            self.light(x, z, S_ if z < cz else N_)
        if not any(KID["street_light"] == v[0] for v in self.bp.blocks.values()):              # (a very small square: one light, wherever there is room for it)
            for (x, z) in ((0, 0), (w - 1, 0), (0, d - 1), (w - 1, d - 1), (0, cz), (w - 1, cz)):
                if self.light(x, z):
                    break
        if self.w >= 13:
            self.piece(cx - 2, 1, "notice_board", N_)
            self.piece(cx + 2, 1, "signpost", N_)
        if bins and self.w >= 13:
            self.piece(cx + 3, 1, "litter_bin")
            if self.tech > 0.3:
                self.piece(cx - 4, 1, "post_box", S_, front=True)
        if self.modern and self.w >= 17:
            self.piece(cx + 5, 1, "vendor" if self.c in ("neo", "meridian") else "news_stand", S_, front=True)
            self.piece(cx - 6, 1, "call_box", S_, front=True)
            for k in (0, 1, 2):
                self.piece(cx + 7 + k, 1, "flower_tub", S_, self.rr.randrange(8))
        if self.old and self.tier < 4 and self.c in ("hearth", "iron", "aurelian", "frost", "stone") and self.w >= 15 and self.rr.random() < 0.7:
            self.piece(*self.near(cx + 5, cz - 5), "stocks", N_, front=True)
        if seats:
            for (x, z, f) in ((1, cz, E_), (w - 2, cz, W_), (cx - 3, d - 2, N_), (cx + 3, d - 2, N_), (1, cz - 3, E_), (w - 2, cz - 3, W_), (1, cz + 3, E_), (w - 2, cz + 3, W_)):
                self.seat(x, z, f)
        for i in range(trees):
            for (x, z) in self.pairs([(3, 3 + i * 5), (3, d - 4 - i * 5)]):
                self.tree(x, z, i)

    def near(self, x, z, r=6):
        """The free cell nearest to a point."""
        for q in range(r + 1):
            for dx in range(-q, q + 1):
                for dz in range(-q, q + 1):
                    c = (x + dx, z + dz)
                    if max(abs(dx), abs(dz)) == q and self.inside(c) and c not in self.busy and c not in self.need:
                        return c
        return (x, z)

    def seat(self, x, z, f, kind="bench"):
        """A bench two long, or as long as there is room for."""
        ok = self.piece(x, z, kind, f)
        if ok:
            lx, lz = LEFT[f]
            self.piece(x + lx, z + lz, kind, f) or self.piece(x - lx, z - lz, kind, f)
        return ok

    def ring_seats(self, r, n=8, off=0.0, kind="bench"):
        """Seats in a ring about the middle, each looking at it."""
        for i in range(n):
            a = (i + off) / n * math.tau
            x, z = int(round(self.cx + math.cos(a) * r)), int(round(self.cz + math.sin(a) * r))
            f = (W_ if x > self.cx else E_) if abs(x - self.cx) >= abs(z - self.cz) else (N_ if z > self.cz else S_)
            self.seat(x, z, f, kind)

    # ------------------------------------------------------------------------------------------------ large pieces
    def plinth(self, cells, h=1, mat=None, edge=True):
        """Ground raised by so many blocks, a cornice round its top."""
        bp = self.bp
        bp.phase = PH_WALL
        for (x, z) in cells:
            for y in range(1, h + 1):
                bp.set(x, y, z, mat or self.stone)
        if edge and h >= 1:
            self.course(h, cells, "cornice", self.carve)

    def statue(self, x, z, h=2, f=N_, text=None, tall=0):
        """The town's statue, on a pedestal: what it remembers stands on it (tall: a figure so many blocks high)."""
        if not self.can(rect(x - 1, z - 1, x + 1, z + 1) if h > 1 else [(x, z)]):
            return False
        bp = self.bp
        base = rect(x - 1, z - 1, x + 1, z + 1) if h > 1 else {(x, z)}
        dx, dz = NEIGH[f]
        st = (x + dx * 2, z + dz * 2) if h > 1 else (x + dx, z + dz)
        self.take(base, [st] if self.inside(st) and st not in self.busy else [])
        bp.phase = PH_WALL
        if h > 1:
            for (q, p) in base:
                bp.set(q, 1, p, self.stone)
            self.course(1, base, "band", self.carve) if self.tier >= 2 else None
            for y in range(2, h + 1):
                bp.set(x, y, z, self.stone)
                if y == h:
                    for g, (ex, ez) in enumerate(NEIGH):
                        self.put(x + ex, y, z + ez, "cornice", g, self.carve)
        else:
            self.put(x, 1, z, "stepped_plinth", f, self.carve)
        text = text or self.spec.get("statue") or "To those who built this place"
        if tall:
            self.figure(x, h + 1, z, tall, f)
            bp.tile(x + dx, 1, z + dz, {"type": "statue", "text": text}) if h > 1 else None
        else:
            bp.phase = PH_FURNISH
            self.put(x, h + 1, z, "monument", f)
            bp.tile(x, h + 1, z, {"type": "statue", "text": text})
        bp.anchor("statue", x, h + 1 if not tall else 1, z, text=text, **({"stand": (st[0], 1, st[1])} if st in self.need else {}))
        return True

    def figure(self, x, y, z, h, f=N_, mat=None, trim=None, pose=None):
        """A figure in stone, so many blocks high: legs, a trunk, a cloak, arms at some business, a head."""
        if h < 9:
            return self.small_figure(x, y, z, h, f, mat, trim, pose)
        s = h / 17.0
        m, t = mat or {"iron": b("oxidized_copper"), "meridian": b("steel_frame"), "ashen": b("rusted_iron"), "neo": b("metal_cladding"), "stone": b("polished_granite"), "sun": b("sandstone"), "frost": b("stone_bricks"),
                       "verdant": b("jade_block"), "aurelian": b("marble"), "elder": b("white_composite")}.get(self.c, b("limestone")), trim or self.gold
        pose = pose or ("raise", "point", "hold", "sword")[self.rr.randrange(4)]
        # facing north, then turned
        cs, sn = ((1, 0), (0, 1), (-1, 0), (0, -1))[f]

        def P(a, q, c):
            c = -c
            return (x + a * s * cs - c * s * sn, y + q * s, z + a * s * sn + c * s * cs) if f in (1, 3) else (x + a * s * cs, y + q * s, z + c * s * cs)
        L = [Limb(P(-1.5, 0.4, 0), P(-1.2, 7.6, 0), 1.2 * s + .22, 1.5 * s + .2, m), Limb(P(1.5, 0.4, 0.6), P(1.2, 7.6, 0), 1.2 * s + .22, 1.5 * s + .2, m),
             Limb(P(0, 8, 0), P(0, 12.4, 0), 2.2 * s + .15, 2.6 * s + .15, m), Limb(P(0, 14.2, 0), P(0, 14.6, 0), 0.9 * s, 0.9 * s, m), Limb(P(0, 16, 0.2), P(0, 16.4, 0.2), 1.45 * s + .25, 1.4 * s + .2, m),
             Limb(P(0, 11.6, -2), P(0, 2.4, -3.2), 1.6 * s + .1, 2.5 * s, m)]
        if pose == "raise":
            L += [Limb(P(3, 12.4, 0), P(4.2, 16.4, 0.6), 0.9 * s + .2, 0.8 * s + .2, m), Limb(P(4.2, 16.8, 0.6), P(4.4, 20.4, 0.8), 0.7 * s + .25, 0.8 * s + .2, m), Limb(P(4.4, 21.6, 0.8), P(4.4, 22.8, 0.8), 0.9 * s + .3, 0.4 * s + .2, t), Limb(P(-3, 12.4, 0), P(-3.6, 8, 1), 0.9 * s + .2, 0.8 * s + .2, m)]
        elif pose == "point":
            L += [Limb(P(3, 12.4, 0), P(3.8, 12.4, 5.4), 0.9 * s + .2, 0.75 * s + .2, m), Limb(P(-3, 12.4, 0), P(-3.4, 8.6, 1.4), 0.9 * s + .2, 0.8 * s + .2, m), Limb(P(-3.4, 8.6, 2), P(-1, 8.6, 2.4), 1.0 * s + .2, 1.0 * s, t)]
        elif pose == "sword":
            L += [Limb(P(3, 12.4, 0), P(1, 8.6, 2.6), 0.9 * s + .2, 0.8 * s + .2, m), Limb(P(-3, 12.4, 0), P(-1, 8.6, 2.6), 0.9 * s + .2, 0.8 * s + .2, m), Limb(P(0, 9.6, 3), P(0, 0.4, 3), 0.45 * s + .28, 0.35 * s + .22, t), Limb(P(-1.6, 8, 3), P(1.6, 8, 3), 0.4 * s + .25, 0.4 * s + .25, t)]
        else:
            L += [Limb(P(3, 12.4, 0), P(2.4, 10, 3), 0.9 * s + .2, 0.8 * s + .2, m), Limb(P(-3, 12.4, 0), P(-2.4, 10, 3), 0.9 * s + .2, 0.8 * s + .2, m), Limb(P(0, 10.6, 3.6), P(0, 11, 3.6), 1.5 * s + .3, 1.3 * s + .2, t)]
        cells = {}
        for q in L:
            for c in q.cells():
                if c[1] >= y and c[1] < self.headroom - 1:
                    cells.setdefault(c, q.mat) if q.mat == m else cells.__setitem__(c, q.mat)
        self.bp.phase = PH_WALL
        for c, q in cells.items():
            if not self.bp.blocks.get(c, (0,))[0]:
                self.bp.set(c[0], c[1], c[2], q)
        return cells

    def small_figure(self, x, y, z, h, f=N_, mat=None, trim=None, pose=None):
        """One cut block by block: five or six high (seven and eight: standing on a step)."""
        m = mat or {"iron": b("oxidized_copper"), "meridian": b("concrete_white"), "ashen": b("rusted_iron"), "neo": b("metal_cladding"), "stone": b("basalt"), "sun": b("sandstone"), "frost": b("stone"),
                    "verdant": b("jade_block"), "aurelian": b("marble"), "elder": b("white_composite")}.get(self.c, b("limestone"))
        t = trim or self.gold
        lx, lz = LEFT[f]
        dx, dz = NEIGH[f]
        at = lambda a, q, k=0: (x + lx * a + dx * k, y + q, z + lz * a + dz * k)                 # noqa: E731  (a to its left, k before it)
        cells = {}
        base = 0
        if h >= 7:
            for a in (-1, 0, 1):
                cells[at(a, 0)] = m
            base = 1
        for a in (-1, 1):
            cells[at(a, base)] = m
        for a in (-1, 0, 1):
            for q in (1, 2, 3):
                cells[at(a, base + q)] = m
        cells[at(0, base + 4)] = m
        cells[at(0, base + 1, -1)] = cells[at(0, base + 2, -1)] = m                              # (a cloak)
        pose = pose or ("raise", "sword", "scales", "book")[self.rr.randrange(4)]
        if pose == "raise":
            cells.update({at(-2, base + 3): m, at(-2, base + 4): m, at(-2, base + 5): t, at(2, base + 3): m, at(2, base + 2): m})
        elif pose == "sword":
            cells.update({at(2, base + 3): m, at(-2, base + 3): m, at(0, base + 2, 1): m, at(0, base + 1, 1): t, at(0, base, 1): t})
        elif pose == "scales":
            cells.update({at(-2, base + 3): m, at(2, base + 3): m, at(-3, base + 3): m, at(3, base + 3): m, at(-3, base + 2): t, at(3, base + 2): t})
        else:
            cells.update({at(2, base + 3): m, at(-2, base + 3): m, at(1, base + 2, 1): t, at(0, base + 2, 1): t})
        self.bp.phase = PH_WALL
        for c, q in cells.items():
            if not self.bp.blocks.get(c, (0,))[0]:
                self.bp.set(c[0], c[1], c[2], q)
        return cells

    def pavilion(self, cx, cz, r, h=4, roof=None, base=1, dome=False, post="column", posts=8, floor=None):
        """An open round (eight-sided) house: a step up, posts, a roof that comes to a point or a dome."""
        cells = chamfer(cx - r, cz - r, cx + r, cz + r, max(1, int(r * 0.6)))
        gates = [(cx, cz - r - 1, S_), (cx, cz + r + 1, N_), (cx - r - 1, cz, E_), (cx + r + 1, cz, W_)] if base else [(cx, cz - r, S_)]
        steps = [(x, z) for (x, z, _f) in gates]
        ring = [c for c in rim(cells)]
        if not self.can(cells | set(steps if base else ())):
            return None
        out = [(x - NEIGH[f][0], z - NEIGH[f][1]) for (x, z, f) in gates] if base else []
        out = [c for c in out if self.inside(c) and c not in self.busy]
        self.take(cells | set(steps if base else ()), [c for c in out[:4]])
        bp = self.bp
        bp.phase = PH_FLOOR
        fl = floor or self.pv[3] if floor or B.LIGHT[self.pv[3]] == 0 else self.stone
        for (x, z) in cells:
            if base:
                bp.set(x, 1, z, self.stone if (x, z) in rim(cells) else fl)
            else:
                bp.set(x, 0, z, fl)
        for (x, z, f) in gates if base else ():
            bp.set(x, 1, z, self.steps, f)
        # posts at the turns of the ring
        want = []
        for i in range(posts):
            a = (i + 0.5) / posts * math.tau
            c = min(ring, key=lambda q: abs(math.atan2(math.sin(math.atan2(q[1] - cz, q[0] - cx) - a), math.cos(math.atan2(q[1] - cz, q[0] - cx) - a))) - 0.002 * math.hypot(q[0] - cx, q[1] - cz))
            if c not in want:
                want.append(c)
        bp.phase = PH_WALL
        for (x, z) in want:
            for y in range(base + 1, base + h):
                self.put(x, y, z, post, 0, self.postm if post == "post" else self.carve)
        top = base + h
        bp.phase = PH_ROOF
        for (x, z) in cells:
            if (x, z) in rim(cells):
                bp.set(x, top, z, self.wall if not dome else self.stone)
        self.course(top, cells, "cornice", self.carve)
        if dome:
            H = r + 1
            self.dome(cx, cz, r - 0.2, top + 1, H, roof or self.domeb, rib=self.stone if r >= 4 else None, ribs=8)
            self.put(cx, top + 2 + H, cz, "finial", 0, M["gold"] if self.tier >= 3 else self.carve)
        else:
            self.hip(cx - r - 1, cz - r - 1, cx + r + 1, cz + r + 1, top + 1, roof or self.roofb)
        bp.set(cx, top, cz, 0)
        return cells, base + 1, top

    def hip(self, x0, z0, x1, z1, y, mat, tip=True, deck=True):
        """A roof of four slopes over a rectangle, tiled, its corners turned (roofs4.turn_stairs), a finial on it."""
        bp = self.bp
        st = STAIR_OF.get(mat)
        bp.phase = PH_ROOF
        if deck:                                                                              # (what the eaves lie on)
            for c in rect(x0 + 1, z0 + 1, x1 - 1, z1 - 1):
                if not bp.blocks.get((c[0], y - 1, c[1]), (0,))[0]:
                    bp.set(c[0], y - 1, c[1], self.ceil)
        k = 0
        while x0 + k <= x1 - k and z0 + k <= z1 - k:
            a, c, e, g = x0 + k, z0 + k, x1 - k, z1 - k
            for x in range(a, e + 1):
                for z in range(c, g + 1):
                    if a < x < e and c < z < g:
                        continue
                    if a == e or c == g or st is None:
                        bp.set(x, y + k, z, mat)
                    else:
                        f = E_ if x == a else W_ if x == e else S_ if z == c else N_
                        if (x in (a, e)) and (z in (c, g)):
                            f = S_ if z == c else N_
                        bp.set(x, y + k, z, st, f)
            k += 1
        if tip:
            cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
            self.put(cx, y + k, cz, "finial", 0, M["gold"] if self.tier >= 3 else self.carve)
        return y + k

    def cupola(self, cx, cz, y, mat, r=2):
        """A little dome, cut by hand: five across, three, one."""
        self.bp.phase = PH_ROOF
        for q in range(r + 1):
            k = r - q
            for c in chamfer(cx - k, cz - k, cx + k, cz + k, 1 if k > 1 else 0) if k else {(cx, cz)}:
                self.bp.set(c[0], y + q, c[1], mat)
        self.put(cx, y + r + 1, cz, "finial", 0, M["gold"] if self.tier >= 2 else self.carve)

    def obelisk(self, cx, cz, h, half=1, mat=None, tip=None):
        """Four sides coming together, high up."""
        bp = self.bp
        base = rect(cx - half - 1, cz - half - 1, cx + half + 1, cz + half + 1)
        if not self.can(base):
            return False
        self.take(base)
        self.plinth(base, 1)
        bp.phase = PH_WALL
        m = mat or self.stone
        for y in range(2, h + 1):
            t = (y - 2) / float(h - 2)
            for (x, z) in rect(cx - half, cz - half, cx + half, cz + half):
                q = abs(x - cx) + abs(z - cz)
                if t < 0.5 or q < 2 * half and t < 0.86 or q == 0:                            # (its corners first, then its faces)
                    bp.set(x, y, z, m)
        for y in range(4, int(h * 0.75), 3):
            for f, (dx, dz) in enumerate(NEIGH):
                bp.set(cx + dx * half, y, cz + dz * half, b("ancient_glyphs") if self.c in ("elder", "sun", "stone") else self.pv[2])
        for y in (h, h + 1):
            bp.set(cx, y, cz, tip or self.gold)
        return True

    # ================================================================================================ the squares
    def _b_square(self):
        bp = self.bp
        self.left_stations = list(self.spec.get("stations") or [])
        self.need = [(self.cx, 1)]
        side = min(self.w, self.d)
        kinds = [k for k, least in SQUARES.get(self.c, SQUARES["hearth"]) if side >= least] or ["small"]
        name = kinds[(int(self.spec.get("seed", 1)) * 2654435761 >> 9) % len(kinds)]
        if self.spec.get("square") and hasattr(self, "_q_" + str(self.spec["square"])):
            name = str(self.spec["square"])                                                   # (the green of a hamlet: city4._plan_lane)
        self.extra["design"] = name
        getattr(self, "_q_" + name)()
        if self.left_stations:
            self.market_anywhere()
        self.dressing()
        seen = self.settle()
        g = next((c for c in sorted(seen, key=lambda q: abs(q[0] - self.cx) + abs(q[1] - self.cz)) if c not in self.busy), (self.cx, 1))
        bp.anchor("door", self.cx, 1, 0, face=N_, outside=(self.cx, 1, -1), inside=(self.cx, 1, 1), main=True, open_air=True)
        bp.anchor("gather", g[0], 1, g[1])
        bp.room("plaza", 0, 0, self.w - 1, self.d - 1, 1, "public", floor=0)
        self.door_x = self.cx
        self.door_at = (self.cx, 1, 0)

    def settle(self):
        """Everything is laid: whoever goes to a thing stands beside it where there is still room.  Returns where one can walk."""
        seen = self.flood()
        for a in self.bp.anchors:
            st = a.get("stand")
            if st is None or st[1] != 1 or (st[0], st[2]) in seen:
                continue
            x, y, z = a["pos"]
            c = next(((x + dx, z + dz) for dx, dz in NEIGH if (x + dx, z + dz) in seen), None)
            if c is not None and a["kind"] not in ("station", "seat"):
                a["stand"] = (c[0], 1, c[1])
            elif a["kind"] in ("hearth", "storage", "trough", "training"):
                del a["stand"]
        return seen

    def _q_small(self):
        """Hardly more than a widening of the road: a well, a tree, a bench."""
        ring = self.p_rings(0, 3.0)
        green = b("grass") if self.c not in ("sun", "ashen", "neo", "meridian") else self.pv[1]
        self.lay(self.p_wild(lambda x, z: green if math.hypot(x - self.cx, z - self.cz) > 3.2 and abs(x - self.cx) > 1 else ring(x, z), share=0.05))
        if self.old or self.c in ("hearth", "sun", "frost", "verdant", "stone", "aurelian"):
            self.piece(self.cx, self.cz, "well_head", N_)
        else:
            self.piece(self.cx, self.cz, "water_pump", N_)
        for (x, z, _f) in self.quads(max(2, self.w // 2 - 2), max(2, self.d // 2 - 2))[2:]:
            self.tree(x, z)
        for (x, z) in self.pairs([(self.cx - 2, self.cz + 1)]):
            self.piece(x, z, "bench", E_ if x < self.cx else W_, front=True)
        self.piece(1, 1, "notice_board", N_, front=True)
        if self.w >= 9 and self.d >= 9:
            self.piece(self.w - 2, 1, "trough" if self.old else "news_stand" if self.c in ("neo", "meridian") else "trough", N_)
            self.light(self.cx + 1, 1, 0, up=2)
            self.piece(1, self.cz, {"meridian": "swing", "neo": "vendor", "sun": "urn_stone", "ashen": "fire_barrel"}.get(self.c, "swing" if self.rr.random() < 0.5 else "hide_rack" if self.c == "frost" else "handcart"), E_, front=True)
            g = {b("grass"), b("moss_block")}
            for _ in range(self.w * self.d // 9):
                x, z = self.rr.randrange(1, self.w - 1), self.rr.randrange(1, self.d - 1)
                if (x, z) not in self.busy and (x, z) not in self.need and self.bp.get(x, 0, z) in g and not self.bp.blocks.get((x, 1, z), (0,))[0]:
                    self.bp.phase = PH_FURNISH
                    self.bp.set(x, 1, z, FLOWER if self.rr.random() < 0.45 else b("grass_tip"), self.rr.randrange(64))
        if self.spec.get("statue") and self.d >= 11:
            self.statue(self.cx, self.cz + 3, h=1)

    # -- hearth
    def _q_market_cross(self):
        self.lay(self.p_rings(8, 4.0))
        cx, cz = self.cx, self.cz
        r = 3 if min(self.w, self.d) >= 17 else 2
        got = self.pavilion(cx, cz, r, h=4, roof=B.ROOF["slate"] if self.tier >= 2 else B.ROOF["shingle"])
        if got:
            cells, y, top = got
            self.bp.phase = PH_FURNISH
            self.put(cx, y, cz, "notice_board", N_)
            for (x, z, f) in ((cx - r + 1, cz - 1, E_), (cx + r - 1, cz + 1, W_)):
                if (x, z) in cells:
                    self.put(x, y, z, "bench", f)
                    self.bp.anchor("seat", x, y, z, face=f, block=KID["bench"])
            self.put(cx, top - 1 if not self.bp.blocks.get((cx, top, cz), (0,))[0] else top, cz, "lantern_eave", 0, 0) if self.bp.blocks.get((cx, top + 1, cz), (0,))[0] else None
        self.market(self.edge_spots(), more=2 if self.w >= 23 else 0)
        self.piece(*self.near(cx - 6, cz + 5), "well_head", N_)
        if self.w >= 17:
            self.piece(*self.near(cx + 6, cz + 5), "handcart", N_, self.rr.randrange(len(K.GOODS)), front=True)
            self.piece(*self.near(cx + 6, cz - 4), "stocks", N_, front=True) if self.old or self.tier < 3 else None
        if self.w >= 21 and self.spec.get("statue"):
            self.statue(cx, cz + r + 5, h=2, f=N_)

    def _q_green(self):
        """Grass, a pond, and a tree that was there before the village."""
        cx, cz, g = self.cx, self.cz, b("grass")
        half = 1

        def at(x, z):
            if x in (0, self.w - 1) or z in (0, self.d - 1) or abs(x - cx) <= half or abs(z - cz) <= half or abs(math.hypot(x - cx, z - cz) - 4.4) < 0.9:
                return 1 if self.tier < 2 else 0
            return g
        self.lay(at)
        self.great_tree(cx, cz)
        q = (max(4, self.w // 4), max(4, self.d // 4))
        r = max(1.6, min(3.4, min(self.w, self.d) / 9.0))
        self.pool({c for c in disc(cx + q[0], cz + q[1], r) if abs(c[0] - cx) > 2 and abs(c[1] - cz) > 2}, curb=False, floor=b("mud") if "mud" in B.BY_NAME else b("dirt"), lily=0.18)
        self.market([(cx - q[0] - 1, cz - q[1], S_), (cx + q[0] + 1, cz - q[1], S_), (cx - q[0] - 1, cz + q[1] + 1, N_)] + self.edge_spots(), more=0)
        for (x, z) in self.pairs([(3, 3), (3, self.d - 4)]):
            self.tree(x, z, 1)
        if self.spec.get("statue") and self.w >= 15:
            self.statue(cx - q[0], cz + q[1] - 1, h=1, f=N_)
        for k in range(2 if self.w >= 19 else 0):
            self.piece(cx - q[0] + k - 3, self.d - 3, "swing", N_)
        for (x, z) in [(self.rr.randrange(2, self.w - 2), self.rr.randrange(2, self.d - 2)) for _ in range(self.w * self.d // 26)]:
            if (x, z) not in self.busy and self.bp.get(x, 0, z) == g and not self.bp.blocks.get((x, 1, z), (0,))[0]:
                self.bp.phase = PH_FURNISH
                self.bp.set(x, 1, z, FLOWER if self.rr.random() < 0.4 else b("grass_tip"), self.rr.randrange(64))

    def great_tree(self, cx, cz, R=None):
        """An old tree with a bench all the way round it."""
        side = min(self.w, self.d)
        R = R or (5.2 if side >= 19 else 4.2 if side >= 15 else 3.4)
        trunk = [(cx, cz)] if side < 15 else [(cx, cz), (cx + 1, cz), (cx, cz + 1), (cx + 1, cz + 1)]
        if not self.can(trunk):
            return False
        bp, r = self.bp, self.rr
        log, leaf = TREES[self.c][0]
        if log in ("palm", "dead"):
            log, leaf = "acacia", "acacia"
        h = int(R + 4)
        L = B.LOG[log] if log in B.LOG else b("log_" + log)
        lv = B.LEAVES[leaf] if leaf in B.LEAVES else b("leaves_" + leaf)
        self.take(trunk)
        bp.phase = PH_WALL
        for (x, z) in trunk:
            bp.set(x, 0, z, b("dirt"))
            for y in range(1, h):
                bp.set(x, y, z, L)
        ox, oz = cx + (0.5 if len(trunk) > 1 else 0), cz + (0.5 if len(trunk) > 1 else 0)
        blobs = [(ox, h + 0.6, oz, R * 0.74)]
        n = 5 if side >= 15 else 4
        for i in range(n):
            a = i / n * math.tau + r.random() * 0.6
            q = R * (0.52 + r.random() * 0.14)
            ex, ey, ez = ox + math.cos(a) * q, h - 1.4 + r.random() * 2.0, oz + math.sin(a) * q
            for t in range(1, 7):
                k = t / 6.0
                bp.set(int(round(ox + (ex - ox) * k)), int(round(h - 3 + (ey - h + 3) * k)), int(round(oz + (ez - oz) * k)), L)
            blobs.append((ex, ey + 0.6, ez, R * (0.46 + r.random() * 0.1)))
        for (x0, y0, z0, q) in blobs:
            for x in range(int(x0 - q) - 1, int(x0 + q) + 2):
                for y in range(int(y0 - q) - 1, int(y0 + q) + 2):
                    for z in range(int(z0 - q) - 1, int(z0 + q) + 2):
                        e = math.sqrt((x - x0) ** 2 + ((y - y0) * 1.3) ** 2 + (z - z0) ** 2)
                        if e <= q and y >= 4 and (e < q - 0.9 or r.random() < 0.8):
                            self.leaf(x, y, z, lv)
        # a bench round it
        hi = 2 if len(trunk) > 1 else 1
        for (x, z, f) in ((cx, cz - 2, N_), (cx, cz + 1 + hi, S_), (cx - 2, cz, W_), (cx + 1 + hi, cz, E_)) + (((cx + 1, cz - 2, N_), (cx + 1, cz + 3, S_), (cx - 2, cz + 1, W_), (cx + 3, cz + 1, E_)) if hi == 2 else ()):
            self.piece(x, z, "bench", f)
        for i in range(3):                                                                    # (lanterns in it)
            a = i * 2.1 + 0.7
            x, z = int(round(ox + math.cos(a) * R * 0.5)), int(round(oz + math.sin(a) * R * 0.5))
            y = next((q for q in range(4, h + 4) if bp.blocks.get((x, q, z), (0,))[0]), None)
            if y and y >= 5 and not bp.blocks.get((x, y - 1, z), (0,))[0]:
                bp.phase = PH_FURNISH
                self.put(x, y - 1, z, "lantern_eave", 0, self.rr.randrange(4))
        return True

    def _q_fountain(self):
        side = min(self.w, self.d)
        self.lay(self.p_star(8) if self.c in ("aurelian", "sun", "elder") else self.p_rings(12, 4.0))
        cx, cz = self.cx, self.cz
        r = 1.6 if side < 13 else 2.6 if side < 21 else 3.6
        if self.pool(disc(cx, cz, r)):
            if r > 2:
                for (x, z) in disc(cx, cz, 1.0 if r < 3 else 1.6):
                    self.bp.set(x, 0, z, self.stone)
                    self.bp.set(x, 1, z, self.stone) if (x, z) in disc(cx, cz, 1.0) else None
                self.jet(cx, cz, 2, 1 if r < 3 else 2)
                if r > 3:
                    for (x, z, _f) in self.quads(2, 2):
                        self.jet(x, z, 0, 1)
            else:
                self.jet(cx, cz, 0, 1)
        k = int(r) + 5
        if side >= 19:                                                                        # four beds about it, hedges round them
            for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                x0, z0 = cx + sx * 3, cz + sz * 3
                x1, z1 = cx + sx * min(self.cx - 3, k + 3), cz + sz * min(self.cz - 3, k + 1)
                cells = {(x, z) for (x, z) in rect(min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1)) if math.hypot(x - cx, z - cz) > r + 3.2}
                if len(cells) < 9:
                    continue
                edge = {c for c in rim(cells)}
                core = cells - edge
                if core and self.bed(core, hue=[self.rr.randrange(64), self.rr.randrange(64)]):
                    self.hedge(sorted(edge))
        self.market(self.edge_spots(), more=1 if self.w >= 25 else 0)
        if side < 15 and self.left_stations:
            self.market_anywhere()
        self.ring_seats(int(r) + 3, 8, 0.5)
        for (x, z) in self.pairs([(2, 2), (2, self.d - 3)] if side >= 15 else []):
            self.tree(x, z)
        if self.spec.get("statue") and self.d >= 17:
            self.statue(cx, self.d - 4, h=2 if side >= 21 else 1, f=N_)

    # -- iron
    def _q_bandstand(self):
        self.lay(self.p_diamond(6))
        cx, cz = self.cx, self.cz
        r = 4 if min(self.w, self.d) >= 23 else 3
        got = self.pavilion(cx, cz, r, h=5, dome=True, post="post", roof=b("oxidized_copper") if self.tier >= 2 else b("roof_tin"))
        if got:
            cells, y, top = got
            self.bp.phase = PH_FURNISH
            for (x, z), f in rim(cells).items():                                              # a rail between the posts, open at the four stairs
                if f >= 0 and not (x == cx or z == cz) and not self.bp.blocks.get((x, y, z), (0,))[0]:
                    self.rail(x, y, z, f, "iron_rail", self.railm, cells)
            for (x, z, k, f) in ((cx - 1, cz, "instrument", N_), (cx + 1, cz, "instrument", N_), (cx, cz + 1, "piano" if self.tier >= 3 else "instrument", N_)):
                self.put(x, y, z, k, f)
            self.put(cx, top, cz, "pendant", 0) if self.bp.blocks.get((cx, top + 1, cz), (0,))[0] else None
        for q in (r + 3, r + 5):
            for x in range(cx - r, cx + r + 1, 2):
                self.piece(x, cz - q, "bench", S_) if x != cx else None
                self.piece(x, cz + q, "bench", N_) if x != cx else None
        self.market([(3, 5, E_), (self.w - 4, 5, W_)] + self.edge_spots(), more=0)
        for (x, z) in self.pairs([(3, self.d - 4), (3, 3)]):
            self.tree(x, z)
        if self.spec.get("statue"):
            self.statue(*self.near(cx - r - 4, cz + 3), h=2 if self.w >= 25 else 1, f=E_)

    def _q_clock(self):
        """A clock with four faces, its works on show below."""
        self.lay(self.p_check(5))
        cx, cz, bp = self.cx, self.cz, self.bp
        big = min(self.w, self.d) >= 21
        h = (15 if big else 11) + self.tier
        base = rect(cx - 2, cz - 2, cx + 2, cz + 2)
        if self.can(base):
            self.take(base, [(cx, cz - 3)])
            self.plinth(base, 1)
            body = rect(cx - 1, cz - 1, cx + 1, cz + 1)
            bp.phase = PH_WALL
            for y in range(2, h + 1):
                for (x, z) in body:
                    corner = abs(x - cx) == 1 and abs(z - cz) == 1
                    bp.set(x, y, z, self.stone if corner else self.wall)
            for y in (6, h - 5):
                self.course(y, body, "band", self.carve)
            for f, (dx, dz) in enumerate(NEIGH):
                x, z = cx + dx, cz + dz
                self.put(x + dx, 2, z + dz, "gear_train", f)
                self.put(x + dx, 3, z + dz, "gear_train", f)
                self.put(x + dx, 4, z + dz, "gauges", f)
            head = rect(cx - 2, cz - 2, cx + 2, cz + 2)                                       # the head, wider than its neck, a face to every side
            for y in range(h - 1, h + 4):
                for (x, z) in rim(head):
                    bp.set(x, y, z, self.stone if abs(x - cx) == 2 and abs(z - cz) == 2 or y in (h - 1, h + 3) else self.wall)
            for (x, z) in head:
                bp.set(x, h - 1, z, self.stone)
            self.course(h - 1, head, "band", self.carve)
            self.course(h + 3, head, "cornice", self.carve)
            for f, (dx, dz) in enumerate(NEIGH):
                self.dial(cx + dx * 2, h + 1, cz + dz * 2, f)
            self.hip(cx - 3, cz - 3, cx + 3, cz + 3, h + 4, B.ROOF["slate"] if self.c != "ashen" else B.ROOF["tin"])
            bp.tile(cx, 1, cz - 2, {"type": "statue", "text": self.spec.get("statue") or "It has never been wrong"})
            bp.anchor("statue", cx, 1, cz - 2, text=self.spec.get("statue") or "It has never been wrong", stand=(cx, 1, cz - 3))
        self.ring_seats(5, 8, 0.5)
        self.market(self.edge_spots(), more=1 if big else 0)
        for (x, z) in self.pairs([(3, 3), (3, self.d - 4)]):
            self.tree(x, z)
        if big and self.tech < 0.9:                                                           # a line of rails across it, and what runs on them
            z = self.d - 6
            if self.can([(x, z) for x in ()]):
                for x in range(self.w):
                    if (x, z) not in self.busy:
                        self.bp.phase = PH_FURNISH
                        self.put(x, 1, z, "rail_track", E_)
                self.piece(cx + 5, z, "ore_tub", E_, force=True) if (cx + 5, z) not in self.busy and self.can([(cx + 5, z)]) else None

    def dial(self, x, y, z, f):
        """A clock's face three blocks across on a wall that looks to f (kit "tower_clock": its hands show the hour)."""
        dx, dz = NEIGH[f]
        self.bp.phase = PH_FURNISH
        self.put(x + dx, y, z + dz, "tower_clock", f)
        self.bp.phase = PH_WALL

    def _q_engine(self):
        """The engine the town grew up round: it still runs."""
        self.lay(self.p_cross(1))
        cx, cz, bp = self.cx, self.cz, self.bp
        base = rect(cx - 3, cz - 2, cx + 3, cz + 2)
        if self.can(base):
            self.take(base, [(cx, cz - 3)])
            self.plinth(base, 1)
            bp.phase = PH_FURNISH
            for (x, k, f) in ((cx - 2, "beam_engine", N_), (cx, "beam_engine", N_), (cx + 2, "pressure_tank", N_)):
                self.put(x, 2, cz, k, f)
            self.put(cx - 1, 2, cz + 1, "pipework", 0, M["copper"])
            self.put(cx + 1, 2, cz + 1, "pipework", 0, M["copper"])
            self.put(cx + 2, 2, cz + 1, "gauges", N_) if False else None
            for (x, z), f in rim(base).items():
                self.rail(x, 2, z, f, "iron_rail", self.railm, base)
            for (x, z, f) in ((cx - 1, cz - 3, N_), (cx + 1, cz - 3, N_)):
                pass
            text = self.spec.get("statue") or "Built by hands that are not in the books"
            bp.tile(cx, 1, cz - 2, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, cz - 2, text=text, stand=(cx, 1, cz - 3))
        self.market(self.edge_spots(), more=1 if self.w >= 23 else 0)
        for i, (x, z) in enumerate(self.pairs([(cx - 6, cz - 4), (cx - 6, cz + 4)])):
            self.piece(x, z, "fire_barrel" if self.tier < 2 else "flower_tub", S_, None if self.tier < 2 else self.rr.randrange(8))
        if self.cold:                                                                         # who is for hire today, and what is left of yesterday's
            for k in range(3):
                self.piece(self.w - 4 - k * 2, self.d - 4, "shell_frame", N_, front=True)
            self.piece(self.w - 10, self.d - 4, "notice_board", N_, front=True)
        self.ring_seats(6, 6, 0.5)

    # -- sun
    def _q_star_pool(self):
        self.lay(self.p_star(8))
        cx, cz = self.cx, self.cz
        r = 2.2 if min(self.w, self.d) < 17 else 3.2 if min(self.w, self.d) < 25 else 4.4
        star = {(x, z) for x in range(self.w) for z in range(self.d) if (abs(x - cx) + abs(z - cz) <= r * 1.42) or (abs(x - cx) <= r and abs(z - cz) <= r)}
        if self.pool(star, floor=b("mosaic_tiles")):
            self.jet(cx, cz, 0, 2)
            for (x, z, _f) in self.quads(int(r), int(r)):
                self.jet(x, z, 0, 1) if r > 3 else None
        q = int(r * 1.42) + 3
        for (x, z, _f) in self.quads(q - 1, q - 1):
            self.tree(x, z, 0)
        for (x, z, f) in ((cx - q - 1, cz, E_), (cx + q + 1, cz, W_), (cx, cz + q + 1, N_)):
            self.piece(x, z, "fire_bowl", f)
        self.market(self.edge_spots(), more=2 if self.w >= 25 else 0)
        self.divan(cx - q - 3, cz + 3)
        self.divan(cx + q + 3, cz + 3)
        if self.spec.get("statue"):
            self.statue(cx, self.d - 4, h=1, f=N_)

    def divan(self, x, z):
        """Rugs in the shade, cushions, a low table with the tea on it."""
        cells = rect(x - 1, z - 1, x + 1, z + 1)
        posts = [(x - 2, z - 2), (x + 2, z - 2), (x - 2, z + 2), (x + 2, z + 2)]
        if not all(self.inside(c) for c in posts) or not self.can(cells | set(posts), [(x, z - 2)]):
            return False
        self.take(cells | set(posts), [(x, z - 2)])
        bp = self.bp
        bp.phase = PH_FURNISH
        for p in posts:
            for y in (1, 2, 3):
                self.put(p[0], y, p[1], "post", 0, self.postm)
        c = dye(CLOTHS[self.c][self.rr.randrange(len(CLOTHS[self.c]))])
        for q in rect(x - 2, z - 2, x + 2, z + 2):
            self.put(q[0], 4, q[1], "canopy", 0, c)
        for q in cells:
            self.put(q[0], 1, q[1], "rug", 0)
        self.put(x, 1, z, "low_table", 0)
        self.put(x, 2, z, "tea_set", 0)
        for (ax, az, f) in ((x - 1, z, E_), (x + 1, z, W_), (x, z + 1, N_)):
            self.put(ax, 1, az, "floor_cushion", f)
            bp.anchor("seat", ax, 1, az, face=f, block=KID["floor_cushion"])
        return True

    def _q_caravan(self):
        """Where the beasts are watered and everything is for sale."""
        self.lay(self.p_wild(self.p_rings(0, 5.0), self.pv[1], 0.1))
        cx, cz = self.cx, self.cz
        self.piece(cx, cz, "well_head", N_)
        for k in range(-2, 3):
            self.piece(cx + k, cz + 3, "trough", N_)
        self.market(self.edge_spots(gap=6), more=4 if self.w >= 21 else 1)
        for (x, z) in self.pairs([(cx - 5, cz + 5), (cx - 6, cz - 4)]):
            self.divan(x, z)
        for (x, z) in self.pairs([(2, 2), (2, self.d - 3), (cx - 3, cz)]):
            self.tree(x, z)
        for i in range(4 if self.w >= 17 else 2):
            self.piece(*self.near(2 + self.rr.randrange(self.w - 4), 2 + self.rr.randrange(self.d - 4)), ("sacks", "basket", "urn", "crate")[i % 4])
        if self.spec.get("statue"):
            self.statue(*self.near(cx + 4, cz - 3), h=1, f=N_)

    def _q_obelisk(self):
        self.lay(self.p_star(4))
        cx, cz = self.cx, self.cz
        big = min(self.w, self.d) >= 21
        self.obelisk(cx, cz, (19 if big else 13) + self.tier, 1, self.stone, b("gold_block") if self.tier >= 2 else b("copper_block"))
        text = self.spec.get("statue") or "Under this stone, the first stone"
        self.bp.tile(cx, 1, cz - 2, {"type": "statue", "text": text})
        self.bp.anchor("statue", cx, 1, cz - 2, text=text, stand=(cx, 1, cz - 3))
        self.need.append((cx, cz - 3))
        for (x, z, f) in self.quads(4, 4):
            self.piece(x, z, "fire_bowl", f)
        if big:                                                                               # two beasts lying before it
            for sx in (-1, 1):
                self.beast(cx + sx * 6, cz - 7, sx)
        self.market(self.edge_spots(), more=2 if big else 0)
        for (x, z) in self.pairs([(3, self.d - 4), (3, cz + 1)]):
            self.tree(x, z)
        self.ring_seats(6, 4, 0.0)

    def beast(self, x, z, side):
        """A lion with a face, lying down."""
        body = rect(x - 1, z - 1, x + 1, z + 4)
        if not self.can(body):
            return False
        self.take(body)
        bp = self.bp
        bp.phase = PH_WALL
        for (q, p) in body:
            bp.set(q, 1, p, self.stone)
        for p in range(z + 1, z + 5):
            for q in range(x - 1, x + 2):
                if abs(q - x) < 1 or p > z + 1:
                    bp.set(q, 2, p, self.stone)
        for y in (2, 3, 4):
            bp.set(x, y, z + 1, self.stone)
        for q in (x - 1, x, x + 1):
            bp.set(q, 4, z + 1, self.pv[2] if q != x else self.stone)
            bp.set(q, 5, z + 1, self.pv[2])
        bp.set(x, 4, z, self.stone)
        for q in (x - 1, x + 1):
            bp.set(q, 2, z - 1, 0)
        return True

    # -- frost
    def _q_stone_ring(self):
        """Stones that were standing before the first house, and the fire between them."""
        self.lay(self.p_wild(self.p_rings(0, 5.0), b("grass"), 0.10))
        cx, cz = self.cx, self.cz
        side = min(self.w, self.d)
        r = 4 if side < 17 else 6 if side < 25 else 7
        hearth = disc(cx, cz, 1.0)
        if self.can(hearth):
            self.take(hearth, [(cx, cz - 2)])
            for (x, z) in hearth:
                self.bp.phase = PH_FURNISH
                self.bp.set(x, 0, z, b("coarse_dirt"))
                self.bp.set(x, 1, z, b("campfire") if (x, z) == (cx, cz) else b("slab_cobble"))
            self.bp.anchor("hearth", cx, 1, cz, block=b("campfire"), stand=(cx, 1, cz - 2))
        n = 7 if side < 21 else 9
        for i in range(n):
            a = (i + 0.5) / n * math.tau - math.pi / 2
            x, z = int(round(cx + math.cos(a) * r)), int(round(cz + math.sin(a) * r))
            f = (W_ if x > cx else E_) if abs(x - cx) >= abs(z - cz) else (N_ if z > cz else S_)
            self.piece(x, z, "rune_stone", f)
        self.ring_seats(3, 6, 0.25)
        self.market(self.edge_spots(), more=1 if side >= 21 else 0)
        for (x, z) in self.pairs([(2, self.d - 3), (2, cz)]):
            self.piece(x, z, "hide_rack", S_) if self.tier < 3 else self.tree(x, z)
        for (x, z) in self.pairs([(4, 3)]):
            self.totem(x, z)
        if self.spec.get("statue") and self.d >= 19:
            self.statue(cx, self.d - 3, h=1, f=N_)

    def totem(self, x, z, h=5):
        """A carved post: faces one over another."""
        if not self.can([(x, z)]):
            return False
        self.take([(x, z)])
        bp = self.bp
        bp.phase = PH_WALL
        log = B.LOG["dark"] if self.c == "frost" else B.LOG[TREES[self.c][0][0]] if TREES[self.c][0][0] in B.LOG else B.LOG["oak"]
        for y in range(1, h + 1):
            bp.set(x, y, z, log)
        bp.phase = PH_FURNISH
        for y in (3, h):
            self.put(x, y, z - 1, "gargoyle", N_, M["pine"] if self.c == "frost" else M["bamboo"]) if self.inside((x, z - 1)) else None
        self.put(x, h + 1, z, "finial", 0, M["gold"] if self.tier >= 3 else M["oak"])
        return True

    def _q_longship(self):
        """The ship they came in, set up on stocks."""
        self.lay(self.p_rings(0, 5.0))
        cx, cz, bp = self.cx, self.cz, self.bp
        L = min(8, self.w // 2 - 5)
        hull = {}
        for i in range(-L, L + 1):
            t = i / float(L)
            half = 2.2 * math.sqrt(max(0.0, 1.0 - abs(t) ** 2.4))
            lift = int(round(3.4 * abs(t) ** 3))
            for j in range(-3, 4):
                if abs(j) <= half + 0.2:
                    hull[(cx + i, cz + j)] = (half, lift, abs(j) > half - 0.9)
        foot = {c for c in hull}
        if self.can(foot, [(cx, cz - 4)]):
            self.take(foot, [(cx, cz - 4)])
            bp.phase = PH_WALL
            wood, dark = b("planks_pine"), b("planks_dark")
            for (x, z), (half, lift, edge) in hull.items():
                y = 3 + lift
                bp.set(x, y, z, dark if edge else wood)
                if edge:
                    bp.set(x, y + 1, z, dark)
                if lift == 0 and z == cz and (x - cx) % 3 == 0:                                # stocks
                    bp.set(x, 1, z, B.LOG["pine"])
                    bp.set(x, 2, z, B.LOG["pine"])
                elif z == cz:
                    for q in range(max(1, y - 1), y):
                        bp.set(x, q, z, dark)
            for sx in (-1, 1):                                                                # stem and stern, and the beast on one
                x = cx + sx * L
                y = 3 + 3
                for k in range(3):
                    bp.set(x + (sx if k == 2 else 0), y + 1 + k, cz, dark)
                self.put(x + sx, y + 4, cz, "finial", 0, M["gold"]) if sx > 0 else self.put(x + sx * 2, y + 3, cz, "gargoyle", W_, M["pine"])
            for y in range(4, 12):
                bp.set(cx, y, cz, B.LOG["pine"])
            for q in range(-3, 4):
                bp.set(cx, 11, cz + q, dark) if q else None
                for y in (8, 9, 10):
                    bp.set(cx, y, cz + q, B.WOOL["red"] if q % 2 else B.WOOL["white"]) if q else None
            for i in range(-L + 3, L - 2, 2):
                for sz in (-1, 1):
                    z = cz + sz * 3
                    if not bp.blocks.get((cx + i, 4, z), (0,))[0] and bp.blocks.get((cx + i, 4, z - sz), (0,))[0]:
                        self.put(cx + i, 4, z, "trophy", N_ if sz < 0 else S_)
            text = self.spec.get("statue") or "Forty came in her. Eleven stepped ashore"
            bp.tile(cx, 1, cz, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, cz, text=text, stand=(cx, 1, cz - 4))
        self.market(self.edge_spots(), more=1 if self.w >= 25 else 0)
        for (x, z) in self.pairs([(3, self.d - 4), (3, 3)]):
            self.tree(x, z)
        self.piece(*self.near(cx - 5, cz + 5), "camp_tripod", N_)
        self.piece(*self.near(cx + 5, cz + 5), "well_head", N_)

    def _q_hot_spring(self):
        """Warm water out of the rock, a deck to sit on, lanterns.  It smells a little."""
        deck = b("planks_dark") if self.c == "frost" else b("planks_cherry")
        self.lay(self.p_check(4))
        cx, cz = self.cx, self.cz
        side = min(self.w, self.d)
        r = 2.4 if side < 17 else 3.6 if side < 25 else 4.6
        rr = self.rr
        pond = {(x, z) for (x, z) in disc(cx, cz, r + 1) if math.hypot(x - cx, (z - cz) * 1.15) < r + 0.7 * math.sin(math.atan2(z - cz, x - cx) * 3 + 1.3)}
        if self.pool(pond, curb=False, floor=b("basalt")):
            for (x, z) in {(x + dx, z + dz) for (x, z) in pond for dx in (-1, 0, 1) for dz in (-1, 0, 1)} - pond:
                if self.inside((x, z)):
                    self.bp.set(x, 0, z, deck if z > cz else b("stone"))
            for i in range(4):
                a = rr.random() * math.tau
                c = (int(round(cx + math.cos(a) * (r + 1.6))), int(round(cz + math.sin(a) * (r + 1.6))))
                if self.can([c]):
                    self.take([c])
                    self.bp.set(c[0], 1, c[1], b("mossy_cobblestone") if i % 2 else b("stone"))
            self.bp.phase = PH_FURNISH
            self.put(cx, 1, cz, "breathing_vent", 0) if False else None
        self.ring_seats(int(r) + 3, 6, 0.0)
        for (x, z, f) in self.quads(int(r) + 2, int(r) + 3):
            self.piece(x, z, "fire_bowl", f)
        for (x, z) in self.pairs([(3, self.d - 4), (3, 3), (cx - int(r) - 5, cz)]):
            self.tree(x, z)
        self.market(self.edge_spots(), more=0)
        if self.spec.get("statue"):
            self.statue(*self.near(cx, self.d - 3), h=1, f=N_)

    # -- verdant
    def _q_root_altar(self):
        """The tree first, then the town."""
        self.lay(self.p_wild(self.p_waves(1.4, 11.0, 4), b("moss_block"), 0.16))
        cx, cz, bp = self.cx, self.cz, self.bp
        side = min(self.w, self.d)
        self.great_tree(cx, cz, 6.2 if side >= 23 else 5.2 if side >= 17 else 4.0)
        L = B.LOG["jungle"]
        for i in range(5):                                                                    # roots over the paving
            a = i / 5.0 * math.tau + 0.5
            for k in range(3, 6 if side >= 17 else 4):
                c = (int(round(cx + 0.5 + math.cos(a) * k)), int(round(cz + 0.5 + math.sin(a) * k)))
                if self.can([c]):
                    self.take([c])
                    bp.phase = PH_WALL
                    bp.set(c[0], 1, c[1], L, 1 if abs(math.cos(a)) > 0.7 else 2)
        for (x, z, _f) in self.quads(max(5, self.w // 4 + 1), max(5, self.d // 4 + 1))[2:]:
            self.pool({c for c in disc(x, z, 1.7)}, curb=False, floor=b("mud") if "mud" in B.BY_NAME else b("dirt"), lily=0.3)
        self.piece(cx, max(3, cz - 5), "house_shrine", N_, front=True)
        self.market(self.edge_spots(), more=1 if side >= 21 else 0)
        for (x, z) in self.pairs([(3, 3), (3, self.d - 4)]):
            self.totem(x, z)
        for _ in range(self.w * self.d // 30):
            c = (self.rr.randrange(1, self.w - 1), self.rr.randrange(1, self.d - 1))
            if c not in self.busy and c not in self.need and self.can([c]):
                self.take([c])
                self.bp.phase = PH_FURNISH
                self.put(c[0], 1, c[1], ("broadleaf", "toadstools", "thistle")[self.rr.randrange(3)], 0, self.rr.randrange(16))
                self.bp.set(c[0], 0, c[1], b("moss_block"))
        if self.spec.get("statue"):
            self.statue(*self.near(cx - 5, cz + 4), h=1, f=N_)

    def _q_flower_court(self):
        self.lay(self.p_diamond(8))
        cx, cz = self.cx, self.cz
        self.pavilion(cx, cz, 2, h=4, post="post", roof=B.ROOF["green"] if self.c != "sun" else B.ROOF["blue"], base=1)
        for (x, z, _f) in self.quads(max(5, self.cx // 2 + 1), max(5, self.cz // 2 + 1)):
            self.bed(disc(x, z, 1.8), hue=[self.rr.randrange(64)])
        self.market(self.edge_spots(), more=1 if self.w >= 23 else 0)
        for (x, z) in self.pairs([(3, self.d - 4), (3, 3)]):
            self.tree(x, z, 1)
        self.piece(cx, cz + 5, "bird_bath", N_)
        if self.spec.get("statue"):
            self.statue(cx, self.d - 3, h=1, f=N_)

    # -- aurelian
    def _q_column(self):
        """A column with a story wound about it, and whoever won standing on top."""
        self.lay(self.p_star(8))
        cx, cz, bp = self.cx, self.cz, self.bp
        big = min(self.w, self.d) >= 21
        h = 17 if big else 11
        base = rect(cx - 2, cz - 2, cx + 2, cz + 2)
        if self.can(base):
            self.take(base, [(cx, cz - 3)])
            self.plinth(base, 1)
            self.plinth(rect(cx - 1, cz - 1, cx + 1, cz + 1), 3)
            bp.phase = PH_WALL
            for y in range(4, h + 1):
                for (x, z) in ((cx, cz), (cx - 1, cz), (cx + 1, cz), (cx, cz - 1), (cx, cz + 1)):
                    bp.set(x, y, z, b("column_marble") if self.tier >= 2 else self.stone)
                a = (y - 4) * 0.9                                                             # the relief, winding up
                f = int(a) % 4
                dx, dz = NEIGH[f]
                self.put(cx + dx * 2, y, cz + dz * 2, "band", f, M["gold"] if self.tier >= 3 else self.carve)
            top = rect(cx - 1, cz - 1, cx + 1, cz + 1)
            for c in top:
                bp.set(c[0], h + 1, c[1], self.stone)
            self.course(h + 1, top, "cornice", self.carve)
            self.figure(cx, h + 2, cz, 7 if big else 5, N_, b("gold_block") if self.tier >= 4 else None)
            text = self.spec.get("statue") or "The names go up it, and round, and out of sight"
            bp.tile(cx, 1, cz - 2, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, cz - 2, text=text, stand=(cx, 1, cz - 3))
        # half a ring of columns with a seat before each (an exedra), behind
        r = min(self.cx, self.cz) - 2
        if big:
            for i in range(9):
                a = math.pi * (0.12 + 0.76 * i / 8.0)
                x, z = int(round(cx + math.cos(a) * r)), int(round(cz + math.sin(a) * r))
                if self.can([(x, z)]):
                    self.take([(x, z)])
                    self.bp.phase = PH_WALL
                    for y in range(1, 5):
                        self.put(x, y, z, "column", 0, self.carve)
                    self.put(x, 5, z, "urn_stone", 0, self.carve) if i % 2 else self.put(x, 5, z, "pinnacle", 0, self.carve)
            self.ring_seats(r - 1, 14, 0.5)
        self.market(self.edge_spots(), more=1 if big else 0)
        for (x, z) in self.pairs([(3, 3)]):
            self.tree(x, z)
        for (x, z, f) in self.quads(5, 5):
            self.piece(x, z, "topiary", f, (1, 0, 3, 4)[self.rr.randrange(4)])

    def _q_long_pool(self):
        """Water that holds the sky, columns either side."""
        self.lay(self.p_check(5))
        cx, cz, bp = self.cx, self.cz, self.bp
        L = max(3, self.cz - 5)
        self.pool(rect(cx - 1, cz - L + 1, cx + 1, cz + L), lily=0.04)
        for k in range(cz - L + 2, cz + L, 4):
            self.jet(cx, k, 0, 1)
        off = min(6, self.cx - 4)
        n = [z for z in range(cz - L, cz + L + 1, 3)]
        if self.w >= 19:
            for sx in (-1, 1):
                x = cx + sx * off
                row = [(x, z) for z in n]
                if self.can(row):
                    self.take(row)
                    bp.phase = PH_WALL
                    for (q, z) in row:
                        for y in range(1, 5):
                            self.put(q, y, z, "column", 0, self.carve)
                    for z in range(n[0], n[-1] + 1):
                        bp.set(x, 5, z, self.stone)
                    self.course(5, {(x, z) for z in range(n[0], n[-1] + 1)}, "cornice", self.carve)
                    for (q, z) in row[::2]:
                        self.put(q, 6, z, "urn_stone", 0, self.carve)
                for z in n[:-1:2]:
                    self.piece(x, z + 1, "bench", W_ if sx > 0 else E_)
        if self.spec.get("statue"):
            self.statue(cx, cz + L + 3 if cz + L + 4 < self.d else self.d - 2, h=2 if self.w >= 23 and cz + L + 5 < self.d else 1, f=N_)
        self.market(self.edge_spots(), more=0)
        for (x, z) in self.pairs([(2, 3), (2, self.d - 4)]):
            self.tree(x, z)

    def _q_forum(self):
        """A platform to speak from, heads of the great in a row, and an arch to come in by."""
        self.lay(self.p_check(4))
        cx, cz, bp = self.cx, self.cz, self.bp
        z0 = self.d - 7
        deck = rect(cx - 5, z0, cx + 5, z0 + 3) if self.w >= 19 else rect(cx - 3, z0, cx + 3, z0 + 2)
        steps = [(cx + q, z0 - 1) for q in (-1, 0, 1)]
        if self.can(deck | set(steps), [(cx, z0 - 2)]):
            self.take(deck | set(steps), [(cx, z0 - 2)])
            self.plinth(deck, 1)
            bp.phase = PH_FURNISH
            for (x, z) in steps:
                bp.set(x, 1, z, self.steps, S_)
            self.put(cx, 2, z0 + 1, "stepped_plinth", N_, self.carve)
            xs = sorted({c[0] for c in deck})
            for x in xs[::2]:
                if x != cx:
                    self.put(x, 2, max(c[1] for c in deck), "bust" if (x - cx) % 4 else "monument", N_)
            for x in (xs[0], xs[-1]):
                for y in range(2, 6):
                    self.put(x, y, z0, "column", 0, self.carve)
                self.put(x, 6, z0, "fire_bowl", 0)
            text = self.spec.get("statue") or "Speak, and be measured"
            bp.tile(cx, 1, z0, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, z0, text=text, stand=(cx, 1, z0 - 2))
        if self.w >= 21 and self.d >= 23:
            piers = [(cx + sx * q, z) for sx in (-1, 1) for q in (2, 3) for z in (3, 4)]
            if self.can(piers):
                self.take(piers)
                self.need.append((cx, 3))
                bp.phase = PH_WALL
                for (x, z) in piers:
                    for y in range(1, 7):
                        bp.set(x, y, z, self.stone)
                for x in range(cx - 3, cx + 4):
                    for z in (3, 4):
                        for y in (7, 8):
                            bp.set(x, y, z, self.stone if y == 7 or abs(x - cx) > 1 else self.pv[3])
                for x in (cx - 1, cx + 1):
                    for z in (3, 4):
                        bp.set(x, 6, z, self.stone)
                top = {(x, z) for x in range(cx - 3, cx + 4) for z in (3, 4)}
                self.course(6, {(x, z) for (x, z) in piers}, "band", self.carve)
                self.course(8, top, "cornice", self.carve)
                for x in (cx - 3, cx + 3):
                    self.put(x, 9, 3, "urn_stone", 0, self.carve)
                self.small_figure(cx, 9, 3, 5, N_, trim=b("gold_block"))
        for q in (z0 - 5, z0 - 7):
            for x in range(cx - 4, cx + 5, 2):
                self.piece(x, q, "bench", S_) if x != cx else None
        self.market([(4, 6, E_), (self.w - 5, 6, W_)] + self.edge_spots(), more=1 if self.w >= 25 else 0)
        if self.w >= 17 and self.d >= 19:
            self.piece(*self.near(cx - 6, 4), "sundial", N_, front=True)
        for (x, z) in self.pairs([(3, 4)]):
            self.tree(x, z)
        self.piece(*self.near(cx + 6, 5), "water_pump", N_)

    # -- meridian
    def _q_grid_jets(self):
        """Water out of the paving, on and off, and children in it."""
        cx, cz = self.cx, self.cz
        self.lay(self.p_check(5))
        r = 2 if min(self.w, self.d) < 21 else 3
        pts = [(cx + i * 2, cz + j * 2) for i in range(-r + 1, r) for j in range(-r + 1, r)]
        self.bp.phase = PH_FLOOR
        for (x, z) in rect(cx - r * 2 + 1, cz - r * 2 + 1, cx + r * 2 - 1, cz + r * 2 - 1):
            self.bp.set(x, 0, z, b("metal_grate"))
        for (x, z) in pts:
            if self.can([(x, z)]):
                self.take([(x, z)])
                self.bp.phase = PH_FURNISH
                self.put(x, 1, z, "fountain_jet", 0)
        self.bp.anchor("water_source", pts[0][0], 1, pts[0][1], face=N_, stand=(pts[0][0], 1, pts[0][1] - 1), block=KID["fountain_jet"])
        self.need.append((pts[0][0], pts[0][1] - 1))
        self.cafe(cx - min(8, self.cx - 4), cz + 3)
        self.market(self.edge_spots(), more=0)
        for z in range(4, self.d - 3, 5):
            for (x, q) in self.pairs([(3, z)]):
                self.tree(x, q, 0, b("metal_grate"))
        self.sculpture(cx + min(8, self.cx - 4), cz + 2)
        if self.spec.get("statue"):
            self.statue(*self.near(cx, self.d - 4), h=1, f=N_)

    def cafe(self, x, z, n=4):
        """Tables under parasols."""
        for i in range(n):
            tx, tz = x + (i % 2) * 4 - 2, z + (i // 2) * 4 - 2
            if not all(self.inside((tx + q, tz)) for q in (-1, 1)):
                continue
            if self.can([(tx, tz)]):
                self.take([(tx, tz)])
                self.bp.phase = PH_FURNISH
                self.put(tx, 1, tz, "parasol_table", 0)
                self.bp.anchor("table", tx, 1, tz, block=KID["parasol_table"])
                for (q, f) in ((-1, E_), (1, W_)):
                    if self.can([(tx + q, tz)]):
                        self.take([(tx + q, tz)])
                        self.put(tx + q, 1, tz, "chair", f)
                        self.bp.anchor("seat", tx + q, 1, tz, face=f, block=KID["chair"], table=(tx, 1, tz))

    def sculpture(self, x, z):
        """Something the council paid for."""
        which = self.rr.randrange(4)
        bp = self.bp
        foot = rect(x - 1, z - 1, x + 1, z + 1)
        if not self.can(foot):
            return False
        self.take(foot)
        bp.phase = PH_WALL
        m = (b("steel_frame"), b("concrete_red"), b("white_composite"), b("metal_cladding"))[self.rr.randrange(4)]
        for c in foot:
            bp.set(c[0], 1, c[1], self.stone)
        if which == 0:                                                                        # a ring on its edge
            R = 3.4
            for a in range(0, 360, 6):
                X, Y = int(round(x + math.cos(math.radians(a)) * R)), int(round(5.4 + math.sin(math.radians(a)) * R))
                bp.set(X, max(2, Y), z, m)
        elif which == 1:                                                                      # boxes that ought to fall
            for i, (ox, oz) in enumerate(((0, 0), (1, 0), (0, 0), (0, 1), (-1, 0))):
                for c in rect(x + ox - 1, z + oz - 1, x + ox, z + oz):
                    for y in (2 + i * 2, 3 + i * 2):
                        bp.set(c[0], y, c[1], m if i % 2 else b("concrete_white"))
        elif which == 2:                                                                      # two leaning on each other
            for y in range(2, 11):
                k = (y - 2) / 8.0
                bp.set(int(round(x - 2 + 2 * k)), y, z, m)
                bp.set(int(round(x + 2 - 2 * k)), y, z, b("concrete_dark"))
        else:                                                                                 # a head, very large, with nothing in it
            self.solid([Limb((x, 5.6, z), (x, 6.4, z), 2.7, 2.6, b("concrete_white")), Limb((x, 2.4, z), (x, 3.4, z), 1.1, 1.2, b("concrete_white"))], hollow=True)
            for c in ((x - 1, 6, z - 3), (x + 1, 6, z - 3), (x - 1, 6, z - 2), (x + 1, 6, z - 2)):
                if bp.blocks.get(c, (0,))[0]:
                    bp.set(c[0], c[1], c[2], b("glass_tinted"))
        return True

    def _q_park(self):
        """Lawns, paths that go where people want to, swings."""
        g = b("grass")
        cx, cz = self.cx, self.cz

        def at(x, z):
            if x in (0, 1, self.w - 1, self.w - 2) or z in (0, 1, self.d - 1, self.d - 2):
                return 0
            q = abs((x - cx) * (self.d / float(self.w)) - (z - cz)) < 1.6 or abs((x - cx) * (self.d / float(self.w)) + (z - cz)) < 1.6
            return 1 if math.hypot(x - cx, z - cz) < 5 else 0 if q else g
        self.lay(at)
        r = 2.6 if self.w >= 21 else 1.8
        if self.pool(disc(cx, cz, r)):
            self.jet(cx, cz, 0, 2)
        for (x, z, i) in ((cx, 4, 0), (cx, self.d - 5, 1), (4, cz, 2), (self.w - 5, cz, 0)):
            self.tree(x + 3, z, i, h=6, big=True)
            self.tree(x - 3, z + 1, i + 1, h=5)
        for k in range(3):
            self.piece(cx - 6 + k, self.d - 4, "swing", N_)
        self.cafe(cx + min(8, self.cx - 3), cz + 1, 2)
        self.ring_seats(int(r) + 3, 6, 0.0)
        self.sculpture(cx - min(8, self.cx - 4), cz - 1) if self.w >= 23 else None
        self.market(self.edge_spots(), more=0)
        if self.spec.get("statue"):
            self.statue(*self.near(cx, cz + int(r) + 5), h=1, f=N_)

    def _q_screens(self):
        """What everybody looks up at."""
        neo = self.c == "neo"
        self.lay(self.p_glow(self.p_check(5), 5) if neo else self.p_check(5))
        cx, cz, bp = self.cx, self.cz, self.bp
        big = min(self.w, self.d) >= 23
        q = 2 if big else 1
        h = 16 if big else 10
        base = rect(cx - q - 1, cz - q - 1, cx + q + 1, cz + q + 1)
        if self.can(base):
            self.take(base, [(cx, cz - q - 2)])
            self.plinth(base, 1, b("concrete_dark"), edge=False)
            body = rect(cx - q, cz - q, cx + q, cz + q)
            bp.phase = PH_WALL
            hue = ("neon_pink", "neon_cyan", "neon_violet", "neon_amber")[self.rr.randrange(4)]
            for y in range(2, h + 1):
                for (x, z) in rim(body):
                    corner = abs(x - cx) == q and abs(z - cz) == q
                    scr = 4 <= y <= h - 2 and not corner
                    bp.set(x, y, z, (b("steel_frame") if not neo else b("concrete_dark")) if corner else b("big_screen") if scr else b("metal_cladding"))
            for (x, z) in body:
                bp.set(x, h + 1, z, b("concrete_dark"))
            for f, (dx, dz) in enumerate(NEIGH):                                              # tubes of light at its edges
                ex, ez = LEFT[f]
                for y in range(3, h + 1):
                    for s in (-1, 1):
                        self.put(cx + dx * (q + 1) + ex * s * q, y, cz + dz * (q + 1) + ez * s * q, "neon_tube", f, M[hue])
            self.put(cx, h + 2, cz, "aerial", 0, M["steel"])
            text = self.spec.get("statue") or "TODAY: MOSTLY FINE"
            bp.tile(cx, 1, cz - q - 1, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, cz - q - 1, text=text, stand=(cx, 1, cz - q - 2))
        for k in range(4 if big else 2):
            self.piece(cx - 8 + k, self.d - 3, "vendor", N_, front=True)
            self.piece(cx + 5 + k, self.d - 3, "play_cabinet" if k % 2 else "vendor", N_, front=True)
        if self.cold:
            for sx in (-1, 1):
                self.piece(cx + sx * (q + 4), cz, "turntable", N_, front=True)
        self.ring_seats(q + 5, 6, 0.5)
        self.market(self.edge_spots(), more=2 if big else 0)
        for (x, z) in self.pairs([(3, 3), (3, self.d - 5)]):
            self.tree(x, z, 0, b("metal_grate"))

    # -- ashen
    def _q_scrap_altar(self):
        """Ribs over a fire.  Nobody remembers what of."""
        self.lay(self.p_wild(self.p_rings(0, 4.0), self.pv[1], 0.2))
        cx, cz, bp = self.cx, self.cz, self.bp
        side = min(self.w, self.d)
        bone = b("blight_bone") if "blight_bone" in B.BY_NAME else b("bone_block")
        r = 4 if side >= 17 else 3
        rows = [cz + q for q in ((-4, -2, 0, 2, 4) if side >= 17 else (-2, 0, 2))]
        feet = [(cx + sx * r, z) for z in rows for sx in (-1, 1)]
        if self.can(feet + [(cx, cz)], [(cx, cz - 2)]):
            self.take(feet + [(cx, cz)], [(cx, cz - 2)])
            bp.phase = PH_WALL
            for z in rows:                                                                    # each pair of ribs an arch, its keystone a joint of the spine
                H = 7 - abs(z - cz) // 3
                for sx in (-1, 1):
                    prev = None
                    for k in range(0, 15):
                        a = k / 14.0 * math.pi / 2
                        c = (int(round(cx + sx * r * math.cos(a) ** 0.8)), 1 + int(round((H - 1) * math.sin(a))), z)
                        if c != prev:
                            bp.set(c[0], c[1], c[2], bone)
                            if prev and abs(prev[0] - c[0]) + abs(prev[1] - c[1]) > 1:
                                bp.set(prev[0], c[1], z, bone)
                            prev = c
            for z in range(rows[0] - 1, rows[-1] + 2):
                bp.set(cx, 8 if side >= 17 and abs(z - cz) < 3 else 7 if side >= 17 else 7, z, b("rusted_iron")) if False else None
                y = max((q for (x_, q, z_), v in bp.blocks.items() if x_ == cx and z_ == z and v[0]), default=6)
                bp.set(cx, y + 1 if z in rows else y if y > 2 else 7, z, bone)
            bp.phase = PH_FURNISH
            self.put(cx, 1, cz, "fire_barrel" if self.tier < 2 else "fire_bowl", 0)
            bp.anchor("hearth", cx, 1, cz, block=KID["fire_barrel" if self.tier < 2 else "fire_bowl"], stand=(cx, 1, cz - 2))
            for z in rows[::2]:
                for sx in (-1, 1):
                    x = cx + sx * (r - 1)
                    y = next((q for q in range(3, 9) if bp.blocks.get((x, q, z), (0,))[0]), None)
                    if y and y >= 4:
                        self.put(x, y - 1, z, "hook_line_off" if False else "chain_hook", 0, self.rr.randrange(K.VARIANTS["load"]) if "load" in K.VARIANTS else 0)
        self.piece(cx, cz + 5 if side >= 17 else cz + 3, "pump_heart", N_, front=True)
        for (x, z) in self.pairs([(cx - r - 2, cz - 3), (cx - r - 2, cz + 3)]):
            self.piece(x, z, "spine_pillar", 0, up=3)
        self.market(self.edge_spots(), more=1 if side >= 21 else 0)
        self.junk(5 if side >= 17 else 3)
        if self.spec.get("statue"):
            self.statue(*self.near(cx - 6, cz + 5), h=1, f=N_)

    def junk(self, n):
        for i in range(n):
            k = ("part_heap", "fire_barrel", "sacks", "husk_pod", "opened_shell", "bin_bags", "crate")[self.rr.randrange(7)]
            c = self.near(2 + self.rr.randrange(max(1, self.w - 4)), 2 + self.rr.randrange(max(1, self.d - 4)))
            self.piece(c[0], c[1], k, self.rr.randrange(4))

    def _q_auction(self):
        """Lot by lot.  They are told to keep still."""
        self.lay(self.p_wild(self.p_check(4), self.pv[2], 0.1))
        cx, cz, bp = self.cx, self.cz, self.bp
        z0 = self.d - 7
        half = min(6, self.cx - 3)
        deck = rect(cx - half, z0, cx + half, z0 + 3)
        steps = [(cx - half - 1, z0 + 1), (cx + half + 1, z0 + 1)]
        if self.can(deck | set(steps), [(cx, z0 - 1)]):
            self.take(deck | set(steps), [(cx, z0 - 1)])
            bp.phase = PH_FLOOR
            for (x, z) in deck:
                bp.set(x, 1, z, b("metal_grate") if (x + z) % 2 else b("rusted_iron"))
            for (x, z), f in zip(steps, (E_, W_)):
                bp.set(x, 1, z, self.steps, f)
            bp.phase = PH_FURNISH
            for i, x in enumerate(range(cx - half + 1, cx + half, 2)):
                self.put(x, 2, z0 + 2, ("shell_frame", "opened_shell", "turntable", "shell_frame", "hide_rack", "opened_shell")[i % 6], N_)
            for x in (cx - half, cx + half):
                for y in range(2, 6):
                    self.put(x, y, z0 + 3, "spine_pillar", 0)
            for x in range(cx - half, cx + half + 1):
                bp.set(x, 6, z0 + 3, b("rusted_iron"))
                if (x - cx) % 3 == 0:
                    self.put(x, 5, z0 + 3, "chain_hook", 0, (x - cx + half) % 4)
            self.put(cx, 2, z0, "stepped_plinth", N_, M["rust"])
        for q in (z0 - 3, z0 - 5):
            for x in range(cx - half + 1, cx + half, 2):
                self.piece(x, q, "bench", S_) if abs(x - cx) > 1 else None
        self.market([(3, 5, E_), (self.w - 4, 5, W_)] + self.edge_spots(), more=0)
        self.piece(*self.near(cx - half - 2, z0 - 1), "limb_rail", N_) if False else None
        self.piece(*self.near(cx + 4, 4), "water_butt", N_)
        for (x, z) in self.pairs([(cx - half - 1, z0 - 2)]):
            self.piece(x, z, "fire_barrel", N_)
        self.junk(4)
        if self.spec.get("statue"):
            self.statue(*self.near(cx - 5, 4), h=1, f=N_)

    def _q_wreck(self):
        """Somebody drove here once, and that was the town."""
        self.lay(self.p_wild(self.p_check(5), self.pv[1], 0.25))
        cx, cz, bp = self.cx, self.cz, self.bp
        hull = rect(cx - 3, cz - 1, cx + 3, cz + 1)
        if self.can(hull, [(cx, cz - 3)]):
            self.take(hull, [(cx, cz - 3)])
            bp.phase = PH_WALL
            for (x, z) in hull:
                bp.set(x, 1, z, b("rusted_iron") if abs(x - cx) not in (2,) or z == cz else b("steel_beam"))
                bp.set(x, 2, z, b("metal_plate") if (x + z) % 3 else b("rusted_iron"))
                if cx - 2 <= x <= cx + 1:
                    bp.set(x, 3, z, b("glass_tinted") if z != cz or x in (cx - 2, cx + 1) else b("rusted_iron"))
                    bp.set(x, 4, z, b("roof_tin"))
            bp.phase = PH_FURNISH
            self.put(cx - 1, 5, cz, "aerial", 0, M["rust"])
            self.put(cx + 1, 5, cz, "watcher", N_) if False else self.put(cx + 1, 5, cz, "fire_bowl", 0)
            text = self.spec.get("statue") or "She got us this far"
            bp.tile(cx, 1, cz - 1, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, cz - 1, text=text, stand=(cx, 1, cz - 3))
        for (x, z, f) in self.quads(5, 4):
            self.piece(x, z, "fire_barrel", f)
        for i, (x, z, f) in enumerate(((cx - 6, cz + 3, N_), (cx - 4, cz + 5, N_), (cx + 4, cz + 5, N_), (cx + 6, cz + 3, N_))):
            self.piece(x, z, ("sofa", "armchair", "camp_seat", "sofa")[i], f)
        self.piece(cx, cz + 5, "camp_tripod", N_)
        self.market(self.edge_spots(), more=1 if self.w >= 19 else 0)
        self.junk(5)
        self.piece(*self.near(cx + 5, 4), "water_butt", N_)

    # -- stone
    def _q_anvil(self):
        """The anvil the first hammer fell on, or so they say; twice the height of a man."""
        self.lay(self.p_star(6))
        cx, cz, bp = self.cx, self.cz, self.bp
        big = min(self.w, self.d) >= 19
        dais = chamfer(cx - 5, cz - 4, cx + 5, cz + 4, 2) if big else chamfer(cx - 4, cz - 3, cx + 4, cz + 3, 1)
        if self.can(dais, [(cx, cz - (6 if big else 5))]):
            self.take(dais, [(cx, cz - (6 if big else 5))])
            self.plinth(dais, 1, b("basalt_bricks"))
            iron, k = b("iron_block"), 1 if big else 0
            bp.phase = PH_WALL
            for (x, z) in rect(cx - 2 - k, cz - 1 - k, cx + 2 + k, cz + 1 + k):
                bp.set(x, 2, z, iron)
            for (x, z) in rect(cx - 1, cz - 1, cx + 1, cz + 1):
                bp.set(x, 3, z, iron)
                bp.set(x, 4, z, iron)
            for x in range(cx - 5 if big else cx - 4, cx + 4):
                half = 1 + k if x > cx - 3 else 0
                for z in range(cz - half, cz + half + 1):
                    bp.set(x, 5, z, iron)
                    bp.set(x, 6, z, iron) if x > cx - 3 else None
            for y in range(7, 13 if big else 11):                                              # the hammer, left standing on it
                bp.set(cx + 1, y, cz, B.LOG["dark"])
            for (x, z) in rect(cx - 1, cz - 1, cx + 3, cz + 1):
                bp.set(x, 7, z, b("polished_granite") if (x, z) != (cx + 1, cz) else B.LOG["dark"])
                bp.set(x, 8, z, b("polished_granite") if (x, z) != (cx + 1, cz) else B.LOG["dark"])
            text = self.spec.get("statue") or "Struck once"
            bp.tile(cx, 1, cz - (4 if big else 3), {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, cz - (4 if big else 3), text=text, stand=(cx, 1, cz - (6 if big else 5)))
        for (x, z, f) in self.quads(7 if big else 5, 6 if big else 4):
            self.piece(x, z, "fire_bowl", f)
        self.market(self.edge_spots(), more=1 if big else 0)
        self.piece(*self.near(cx - 6, self.d - 4), "well_head", N_)
        self.ring_seats(8 if big else 6, 4, 0.0)

    def _q_ancestors(self):
        """They stand in a ring and look at you."""
        self.lay(self.p_rings(8, 4.0))
        cx, cz = self.cx, self.cz
        side = min(self.w, self.d)
        r = 4 if side < 17 else 6 if side < 25 else 8
        n = 6 if side < 21 else 8
        for i in range(n):
            a = (i + 0.5) / n * math.tau - math.pi / 2
            x, z = int(round(cx + math.cos(a) * r)), int(round(cz + math.sin(a) * r))
            f = (W_ if x > cx else E_) if abs(x - cx) >= abs(z - cz) else (N_ if z > cz else S_)
            self.statue(x, z, h=3 if side >= 25 else 2 if side >= 21 else 1, f=f, text=self.spec.get("statue") if i == n // 2 else "A name, and what was carried")
        mid = disc(cx, cz, 1.4)
        if self.can(mid, [(cx, cz - 3)]):
            self.take(mid, [(cx, cz - 3)])
            self.plinth(mid, 1, b("basalt_bricks"))
            self.bp.phase = PH_FURNISH
            self.put(cx, 2, cz, "fire_bowl", 0)
            self.bp.anchor("hearth", cx, 2, cz, block=KID["fire_bowl"], stand=(cx, 1, cz - 3))
        self.market(self.edge_spots(), more=1 if side >= 23 else 0)
        self.piece(*self.near(3, self.d - 4), "water_pump", N_)

    # -- neo
    def _q_shrine(self):
        """A gate, a gate, a gate, and something small at the end of them."""
        self.lay(self.p_check(4))
        cx, cz, bp = self.cx, self.cz, self.bp
        gates = [z for z in range(3, self.d - 7, 4)][:4]
        red = b("lacquer_red")
        for z in gates:
            feet = [(cx - 2, z), (cx + 2, z)]
            if self.can(feet):
                self.take(feet)
                bp.phase = PH_WALL
                for (x, _z) in feet:
                    for y in range(1, 6):
                        bp.set(x, y, z, red)
                for x in range(cx - 2, cx + 3):
                    bp.set(x, 4, z, red) if abs(x - cx) < 2 else None
                for x in range(cx - 3, cx + 4):
                    bp.set(x, 6, z, b("planks_dark"))
                self.need += [(cx, z)]
        z0 = self.d - 5
        hall = rect(cx - 2, z0, cx + 2, z0 + 2)
        if self.can(hall, [(cx, z0 - 1)]):
            self.take(hall, [(cx, z0 - 1)])
            bp.phase = PH_WALL
            for (x, z) in hall:
                bp.set(x, 1, z, b("planks_dark"))
                bp.set(x, 5, z, b("roof_kawara"))
            for (x, z) in ((cx - 2, z0), (cx + 2, z0), (cx - 2, z0 + 2), (cx + 2, z0 + 2)):
                for y in (2, 3, 4):
                    bp.set(x, y, z, red)
            for x in range(cx - 1, cx + 2):
                for y in (2, 3, 4):
                    bp.set(x, y, z0 + 2, b("paper_screen"))
            for x in range(cx - 3, cx + 4):
                for (z, f) in ((z0 - 1, S_), (z0 + 3, N_)):
                    if 0 <= z < self.d and (x, 5, z) not in bp.blocks or not bp.blocks.get((x, 5, z), (0,))[0]:
                        bp.set(x, 5, z, b("stairs_kawara"), f)
                bp.set(x, 6, z0 + 1, b("roof_kawara"))
                for (z, f) in ((z0, S_), (z0 + 2, N_)):
                    bp.set(x, 6, z, b("stairs_kawara"), f)
            bp.phase = PH_FURNISH
            self.put(cx, 2, z0 + 1, "house_shrine", N_)
            bp.anchor("worship", cx, 2, z0 + 1, stand=(cx, 1, z0 - 1))
            for x in (cx - 1, cx + 1):
                self.put(x, 4, z0, "lantern_eave", 0, dye("red"))
        for z in range(4, self.d - 4, 4):
            for (x, q) in self.pairs([(cx - 4, z)]):
                self.piece(x, q, "street_light", 0)
        for (x, z) in self.pairs([(3, 4), (3, self.d - 5), (cx - 6, cz)]):
            self.tree(x, z, 0)
        self.market(self.edge_spots(), more=2 if self.w >= 23 else 0)
        for k in range(3):
            self.piece(self.w - 3, 5 + k, "vendor", W_, front=True)
        self.piece(*self.near(cx + 5, cz + 1), "water_pump", N_)
        if self.spec.get("statue"):
            self.statue(*self.near(cx - 5, cz + 3), h=1, f=E_)

    # -- elder
    def _q_star_ring(self):
        """Rings within rings.  On one night of the year the light comes through all of them."""
        self.lay(self.p_star(8))
        cx, cz, bp = self.cx, self.cz, self.bp
        side = min(self.w, self.d)
        r = 4 if side < 17 else 6 if side < 25 else 8
        gold, white = self.gold, self.wall
        for i in range(8):                                                                    # eight horns, bent over the middle
            a = (i + 0.5) / 8 * math.tau
            foot = (int(round(cx + math.cos(a) * r)), int(round(cz + math.sin(a) * r)))
            if not self.can([foot]):
                continue
            self.take([foot])
            bp.phase = PH_WALL
            H = r + 3
            last = None
            for k in range(0, 13):
                t = k / 12.0
                q = r * (1.0 - 0.42 * t * t)
                c = (int(round(cx + math.cos(a) * q)), 1 + int(round(H * t)), int(round(cz + math.sin(a) * q)))
                if last and sum(abs(c[j] - last[j]) for j in range(3)) > 1:
                    bp.set(last[0], c[1], last[2], white)
                bp.set(c[0], c[1], c[2], gold if k == 12 else b("ancient_trim") if k % 4 == 2 else white)
                last = c
            bp.phase = PH_FURNISH
            self.put(last[0], last[1] + 1, last[2], "crystal_cluster", 0, i % 16)
        mid = disc(cx, cz, 1.4)
        if self.can(mid, [(cx, cz - 3)]):
            self.take(mid, [(cx, cz - 3)])
            self.plinth(mid, 1, b("ancient_bricks"))
            bp.phase = PH_FURNISH
            self.put(cx, 2, cz, "monument", 0)
            text = self.spec.get("statue") or "We counted them. There was one more than last time"
            bp.tile(cx, 2, cz, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 2, cz, text=text, stand=(cx, 1, cz - 3))
        self.ring_seats(r - 1, 8, 0.0)
        self.market(self.edge_spots(), more=0)
        for (x, z) in self.pairs([(2, 3), (2, self.d - 4)]):
            self.tree(x, z)
        self.piece(*self.near(cx + r + 2, cz + 2), "bird_bath", N_)

    def _q_orrery(self):
        """Hoops of gold about a lamp; what they show is not this sky."""
        self.lay(self.p_rings(12, 3.0))
        cx, cz, bp = self.cx, self.cz, self.bp
        side = min(self.w, self.d)
        R = 3.6 if side < 21 else 5.0
        base = disc(cx, cz, 1.6)
        if self.can(base, [(cx, cz - 3)]):
            self.take(base, [(cx, cz - 3)])
            self.plinth(base, 1, self.wall)
            bp.phase = PH_WALL
            yc, R0 = R + 4.0, R
            for y in range(2, int(yc - 0.6)):
                bp.set(cx, y, cz, self.wall if y % 3 else self.gold)
            for (tilt, turn, mat, R) in ((0.0, 0.0, self.gold, R), (math.pi / 2, math.pi / 2, b("ancient_trim"), R), (math.pi / 4, 0.0, self.gold, R - 1.7)):
                last = None
                n = int(R * 9)
                for i in range(n + 1):
                    a = i / float(n) * math.tau
                    px, py, pz = math.cos(a) * R, 0.0, math.sin(a) * R
                    py, pz = py * math.cos(tilt) - pz * math.sin(tilt), py * math.sin(tilt) + pz * math.cos(tilt)
                    px, pz = px * math.cos(turn) - pz * math.sin(turn), px * math.sin(turn) + pz * math.cos(turn)
                    c = (int(round(cx + px)), int(round(yc + py)), int(round(cz + pz)))
                    if last and sum(abs(c[j] - last[j]) for j in range(3)) > 1:
                        bp.set(last[0], c[1], last[2], mat)
                    bp.set(c[0], c[1], c[2], mat)
                    last = c
            y = int(round(yc))
            for q in range(int(yc - 0.6), y + 1):
                bp.set(cx, q, cz, b("rune_lamp"))
            for c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)):
                bp.set(cx + c[0], y + c[1], cz + c[2], b("rune_lamp"))
            for q in range(1, int(R0) + 1):                                                    # the axle that holds them
                for s in (-1, 1):
                    if not bp.blocks.get((cx + s * q, y, cz), (0,))[0]:
                        bp.set(cx + s * q, y, cz, self.wall)
            text = self.spec.get("statue") or "It is set for a place with two moons"
            bp.tile(cx, 1, cz - 1, {"type": "statue", "text": text})
            bp.anchor("statue", cx, 1, cz - 1, text=text, stand=(cx, 1, cz - 3))
        self.ring_seats(5 if side < 21 else 7, 8, 0.5)
        self.market(self.edge_spots(), more=0)
        for (x, z, f) in self.quads(max(4, self.cx - 4), max(4, self.cz - 4)):
            self.piece(x, z, "rune_stone", f)
        for (x, z) in self.pairs([(2, self.cz - 3)]):
            self.tree(x, z)
        self.piece(*self.near(cx + 6, cz + 4), "bird_bath", N_)

    def _q_silent_pool(self):
        """Still water, stepping stones, a crystal in the middle that is never quite still."""
        self.lay(self.p_rings(0, 4.0))
        cx, cz, bp = self.cx, self.cz, self.bp
        side = min(self.w, self.d)
        r = 3.0 if side < 17 else 4.6 if side < 25 else 6.0
        cells = disc(cx, cz, r)
        if self.pool(cells, lily=0.06):
            bp.phase = PH_FURNISH
            for (x, z) in disc(cx, cz, 1.0):
                bp.set(x, 0, z, self.wall)
                bp.set(x, 1, z, 0)
            self.put(cx, 1, cz, "crystal_cluster", 0, 3)
            for (x, z, _f) in self.quads(1, 1):
                pass
            for i in range(6):
                a = i / 6.0 * math.tau + 0.4
                x, z = int(round(cx + math.cos(a) * (r - 0.8))), int(round(cz + math.sin(a) * (r - 0.8)))
                if (x, z) in cells:
                    bp.set(x, 0, z, b("rune_lamp"))
                    bp.set(x, 1, z, 0)
        for (x, z, f) in self.quads(int(r) + 2, int(r) + 2):
            self.piece(x, z, "rune_stone", f)
        self.ring_seats(int(r) + 3, 8, 0.0)
        self.market(self.edge_spots(), more=0)
        for (x, z) in self.pairs([(2, 3), (2, self.d - 4)]):
            self.tree(x, z)
        if self.spec.get("statue"):
            self.statue(cx, self.d - 3, h=1, f=N_)


# the squares of each people: (design, the least side it needs)
SQUARES = {
    "hearth": (("market_cross", 13), ("green", 13), ("fountain", 9)),
    "iron": (("bandstand", 17), ("clock", 13), ("engine", 13), ("fountain", 9)),
    "sun": (("star_pool", 13), ("caravan", 11), ("obelisk", 13), ("flower_court", 17)),
    "frost": (("stone_ring", 13), ("longship", 21), ("hot_spring", 13)),
    "verdant": (("root_altar", 13), ("flower_court", 13), ("green", 13)),
    "aurelian": (("column", 13), ("long_pool", 15), ("forum", 15), ("fountain", 9)),
    "meridian": (("grid_jets", 15), ("park", 17), ("screens", 13), ("fountain", 9)),
    "ashen": (("scrap_altar", 13), ("auction", 17), ("wreck", 13)),
    "stone": (("anvil", 13), ("ancestors", 13), ("stone_ring", 13)),
    "neo": (("shrine", 15), ("screens", 13), ("hot_spring", 15)),
    "elder": (("star_ring", 13), ("orrery", 13), ("silent_pool", 13)),
}

BUILDERS = {"plaza": "square", "garden": "garden", "graveyard": "graveyard", "field": "field", "camp": "camp", "windmill": "windmill", "lighthouse": "lighthouse", "market_hall": "market_hall", "mine": "mine", "pagoda": "pagoda"}


def build(spec):
    """(blueprint, engine) of an open place, or of what stands alone in one."""
    from .lone import Lone
    eng = Lone(spec, BUILDERS[spec["kind"]])
    bp = eng.build()
    return bp, eng


assert PH_OPEN and PH_ROOF and random

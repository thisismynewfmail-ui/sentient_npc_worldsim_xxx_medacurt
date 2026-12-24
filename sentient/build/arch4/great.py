"""The great works of generation 4: megastructures at their true scale (docs/generation4.md).

Every people has one that nobody else would build, and the great cities have several: a tower of thirty storeys, a domed basilica, a
station under a vault of glass and iron, a cathedral with two spires, a stepped mountain of terraces and gardens, a tree with a town
in it, a gate cut for giants, twin towers bridged in the sky, a landship wrecked and lived in, a spire that turns as it climbs, a
figure sixty blocks high with a stair inside - and the works, where the androids come from.

They are raised out of the same few things: storeys of any outline one over another (mass), a shaft of stairs up through them (core),
domes, vaults, spires, and shapes filled from rounded limbs (solid).  Everything can be walked: every floor hangs on a stair, every
terrace has a door and a rail, and validate.check walks each one before it is let into a town, as it does every other building.
"""
import math
import random

from ...world import blocks as B, kit as K
from ..blueprint import PH_FOUND, PH_FLOOR, PH_WALL, PH_ROOF, PH_OPEN, PH_FURNISH
from ..house_engine import N_, E_, S_, W_
from ..structures.engine import BuildFailed
from ..structures.megas3 import MegaEngine, flights

b = B.bid
KID = B.KIT_ID
M = K.MAT_ID
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))

# what each people raises them of: wall, second wall, carved stone (the kit's), roof, dome, floor, paving, glass, lamp, precious
SKIN = {
    "hearth": ("stone_bricks", "limestone_bricks", "limestone", "roof_red", "roof_slate", "planks_oak", "cobblestone", "glass", "lamp_block", "gold_block"),
    "iron": ("bricks", "limestone_bricks", "limestone", "roof_slate", "oxidized_copper", "checker_tiles", "brick_pavers", "glass", "lamp_block", "brass_block"),
    "sun": ("sandstone_bricks", "terracotta_orange", "sandstone", "roof_terracotta", "mosaic_tiles", "sandstone", "sandstone_bricks", "glass_teal", "lamp_block", "gold_block"),
    "frost": ("stone_bricks", "polished_granite", "greystone", "roof_slate", "roof_slate", "planks_pine", "stone_bricks", "stained_glass", "lamp_block", "iron_block"),
    "verdant": ("planks_jungle", "moss_block", "bamboo", "roof_green", "green_tiles", "planks_jungle", "moss_block", "glass_teal", "lamp_block", "jade_block"),
    "aurelian": ("marble", "limestone_bricks", "marble", "roof_terracotta", "oxidized_copper", "marble_tiles", "limestone", "stained_glass", "lamp_block", "gold_block"),
    "meridian": ("concrete_white", "facade_panel", "concrete", "concrete_gray", "white_composite", "terrazzo", "sidewalk", "glass_tinted", "led_panel", "steel_frame"),
    "ashen": ("rusted_iron", "metal_plate", "rust", "roof_tin", "rusted_iron", "metal_plate", "metal_plate", "glass_tinted", "lamp_block", "copper_block"),
    "stone": ("stone_bricks", "polished_granite", "granite", "basalt_bricks", "basalt_bricks", "polished_granite", "stone_bricks", "stained_glass", "rune_lamp", "gold_block"),
    "neo": ("concrete_dark", "metal_cladding", "dark_concrete", "roof_kawara", "metal_cladding", "terrazzo", "sidewalk", "hex_glass", "led_panel", "neon_pink"),
    "elder": ("white_composite", "ancient_bricks", "ancient", "jade_block", "glass_teal", "marble_tiles", "ancient_tiles", "glass_teal", "rune_lamp", "gold_block"),
}


def disc(cx, cz, r):
    q = r * r + r * 0.35
    R = int(r) + 1
    return {(x, z) for x in range(int(cx) - R, int(cx) + R + 2) for z in range(int(cz) - R, int(cz) + R + 2) if (x - cx) ** 2 + (z - cz) ** 2 <= q}


def rect(x0, z0, x1, z1):
    return {(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def chamfer(x0, z0, x1, z1, c):
    """A rectangle with its corners cut off, c blocks of each."""
    return {(x, z) for (x, z) in rect(x0, z0, x1, z1) if min(x - x0, x1 - x) + min(z - z0, z1 - z) >= c}


def turned(cx, cz, half, ang):
    """A square of this half side, turned about its middle."""
    c, s = math.cos(ang), math.sin(ang)
    R = int(half * 1.5) + 1
    out = set()
    for x in range(int(cx) - R, int(cx) + R + 2):
        for z in range(int(cz) - R, int(cz) + R + 2):
            u, v = (x - cx) * c + (z - cz) * s, (z - cz) * c - (x - cx) * s
            if abs(u) <= half + 0.3 and abs(v) <= half + 0.3:
                out.add((x, z))
    return out


_RIMS = {}                                                    # (asked for over and over while a storey is laid)


def rim(cells):
    """The cells on the edge, corners and all: (x, z) -> the way they look out (the widest open side)."""
    key = frozenset(cells)
    out = _RIMS.get(key)
    if out is not None:
        return out
    if len(_RIMS) > 240:
        _RIMS.clear()
    out = _RIMS[key] = {}
    for (x, z) in cells:
        fs = [f for f, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) not in cells]
        if fs:
            out[(x, z)] = fs[0] if len(fs) == 1 else next((f for f in fs if f in (0, 2)), fs[0])
        elif any((x + dx, z + dz) not in cells for dx in (-1, 1) for dz in (-1, 1)):
            out[(x, z)] = -1                                   # (an inward corner)
    return out


class Limb:
    """One rounded part of a figure: a capsule from a to b, its radius going from ra to rb, squashed by k along x, y, z."""
    __slots__ = ("a", "b", "ra", "rb", "mat", "k", "box")

    def __init__(self, a, b_, ra, rb, mat, k=(1.0, 1.0, 1.0), box=False):
        self.a, self.b, self.ra, self.rb, self.mat, self.k, self.box = a, b_, ra, rb, mat, k, box

    def cells(self):
        (ax, ay, az), (bx, by, bz) = self.a, self.b
        kx, ky, kz = self.k
        r = max(self.ra, self.rb)
        dx, dy, dz = (bx - ax) / kx, (by - ay) / ky, (bz - az) / kz
        L = dx * dx + dy * dy + dz * dz or 1e-9
        for x in range(int(math.floor(min(ax, bx) - r * kx)), int(math.ceil(max(ax, bx) + r * kx)) + 1):
            for y in range(int(math.floor(min(ay, by) - r * ky)), int(math.ceil(max(ay, by) + r * ky)) + 1):
                for z in range(int(math.floor(min(az, bz) - r * kz)), int(math.ceil(max(az, bz) + r * kz)) + 1):
                    px, py, pz = (x - ax) / kx, (y - ay) / ky, (z - az) / kz
                    t = max(0.0, min(1.0, (px * dx + py * dy + pz * dz) / L))
                    qx, qy, qz = px - dx * t, py - dy * t, pz - dz * t
                    rr = self.ra + (self.rb - self.ra) * t
                    d = max(abs(qx), abs(qy), abs(qz)) if self.box else math.sqrt(qx * qx + qy * qy + qz * qz)
                    if d <= rr:
                        yield (x, y, z)


class Great(MegaEngine):
    def __init__(self, spec, arch, style):
        super().__init__(spec, arch, style)
        sk = SKIN.get(self.cult, SKIN["hearth"])
        self.wall, self.wall2 = b(sk[0]), b(sk[1])
        self.carved = M.get(sk[2], 0)
        self.roofb, self.domeb, self.floorb, self.pave, self.glass, self.lamp, self.gold = (b(q) for q in sk[3:10])
        self.recs = []                                          # rooms as they were furnished: (name, y, k, plan)
        self.rr = random.Random(int(spec.get("seed", 1)) * 65537 + 77)
        self.quiet = set()                                      # storeys (their floor's y) nobody has a post on
        self.steps = B.STAIRS[{"meridian": "concrete", "neo": "composite", "elder": "marble", "ashen": "copper", "sun": "sandstone", "aurelian": "marble", "stone": "basalt", "iron": "limestone",
                               "verdant": "oak"}.get(self.cult, "stone")]

    # ---------------------------------------------------------------------------------------------- pieces
    def kit(self, x, y, z, kind, f, mat=None):
        self.bp.set(x, y, z, KID[kind], K.meta(f, self.carved if mat is None else mat if isinstance(mat, int) else M[mat]))

    def ground(self, cells, floor=None, pave=None):
        """The whole lot founded, the building's own floor laid in it."""
        bp = self.bp
        bp.phase = PH_FOUND
        fl, pv = floor or self.floorb, pave or self.pave
        for x in range(self.w):
            for z in range(self.d):
                bp.set(x, -1, z, b("stone"))
                bp.set(x, 0, z, fl if (x, z) in cells else pv)

    def storey(self, y, cells, skin, h=4, floor=None, edge=None, skip=()):
        """One storey: its slab at y (none at the ground), walls of skin(x, z, f, h) on its edge."""
        bp = self.bp
        rm = rim(cells)
        if y > 0:
            bp.phase = PH_FLOOR
            for c in cells:
                if c not in skip:
                    bp.set(c[0], y, c[1], (edge if edge is not None else self.wall) if c in rm else floor or self.floorb)
        bp.phase = PH_WALL
        for (x, z), f in rm.items():
            for q in range(1, h):
                v = skin(x, z, f, q)
                if v is None:
                    continue
                if isinstance(v, tuple):
                    bp.set(x, y + q, z, v[0], v[1])
                else:
                    bp.set(x, y + q, z, v)
        return rm

    def lid(self, y, cells, over=(), roof=None, rail="balustrade", rail_mat=None, crest=True):
        """What of a storey has nothing over it is roof, or a terrace with a rail."""
        bp = self.bp
        open_ = set(cells) - set(over)
        rm = rim(cells)
        bp.phase = PH_ROOF
        for (x, z) in open_:
            bp.set(x, y, z, self.wall if (x, z) in rm else roof or self.pave)
        if rail:
            for (x, z), f in rm.items():
                if (x, z) in open_ and f >= 0:
                    self.rail(x, y + 1, z, f, rail, rail_mat, cells)
        return open_

    def rail(self, x, y, z, f, kind="balustrade", mat=None, cells=None):
        """A piece of rail on the edge of a floor (its back to the drop), turned at the corners."""
        out = {q for q, (dx, dz) in enumerate(NEIGH) if (x + dx, z + dz) not in cells} if cells is not None else {f}
        if kind == "wall":
            self.bp.set(x, y, z, mat or self.wall)
        elif len(out) >= 2:
            if kind == "iron_rail":
                for q in range(4):
                    if {(q + 2) & 3, (q + 3) & 3} <= out:
                        self.kit(x, y, z, "rail_corner", q, mat)
                        break
            else:
                self.bp.set(x, y, z, self.wall)                    # (a pier at the corner, and an urn on it)
                self.kit(x, y + 1, z, "urn_stone", 0, mat)
        else:
            self.kit(x, y, z, kind, (f + 2) & 3, mat)

    def course(self, y, cells, kind="cornice", mat=None, every=1):
        """A band or a cornice round the outside of a storey, corners and all."""
        rm = rim(cells)
        self.bp.phase = PH_ROOF
        for (x, z), f in rm.items():
            for q, (dx, dz) in enumerate(NEIGH):
                c = (x + dx, z + dz)
                if c in cells or self.bp.blocks.get((c[0], y, c[1])) is not None:
                    continue
                n = [p for p, (ex, ez) in enumerate(NEIGH) if (c[0] + ex, c[1] + ez) in cells]
                if len(n) >= 2 and kind + "_inner" in KID:
                    s = set(n)
                    # an inward corner: the wall behind it and at its left
                    for p in range(4):
                        if (p + 2) & 3 in s and (p + 3) & 3 in s:
                            self.kit(c[0], y, c[1], kind + "_inner", p, mat)
                            break
                else:
                    self.kit(c[0], y, c[1], kind, q, mat)
        if kind + "_corner" in KID:
            for (x, z) in rm:
                for q in range(4):
                    a, c2 = NEIGH[q], NEIGH[(q + 1) & 3]
                    if (x + a[0], z + a[1]) not in cells and (x + c2[0], z + c2[1]) not in cells:
                        c = (x + a[0] + c2[0], z + a[1] + c2[1])
                        if c not in cells and self.bp.blocks.get((c[0], y, c[1])) is None and not any((c[0] + e[0], c[1] + e[1]) in cells for e in NEIGH):
                            self.kit(c[0], y, c[1], kind + "_corner", (q + 1) & 3, mat)

    def core(self, sx, sz, f0, f1, wall=None, skip_doors=(), side=N_):
        """A shaft of stairs from the floor at f0 to the floor at f1: six blocks by four, its doors to the north of its landing.
        Returns the cells it takes up and the cell before its doors."""
        bp = self.bp
        wall = wall or self.wall2
        box = rect(sx - 1, sz - 1, sx + 4, sz + 2)
        bp.phase = PH_WALL
        for y in range(f0 + 1, f1 + 4):
            for (x, z) in box:
                e = x in (sx - 1, sx + 4) or z in (sz - 1, sz + 2)
                bp.set(x, y, z, wall if e else 0)
        for f in range(f0, f1 + 1, 4):
            for (x, z) in box:
                if f > 0:
                    bp.set(x, f, z, self.floorb)
        flights(bp, sx, sz, f0, f1, self.steps, self.floorb, self.floorb)
        bp.phase = PH_OPEN
        for f in range(f0, f1 + 1, 4):
            if f in skip_doors:
                continue
            for y in (f + 1, f + 2):
                bp.set(sx, y, sz - 1, 0)
        for f in range(f0, f1, 4):
            for (x, z) in ((sx + 1, sz), (sx + 2, sz), (sx + 3, sz), (sx + 3, sz + 1), (sx + 2, sz + 1), (sx + 1, sz + 1)):
                self.stair_cells.add((x, f // 4, z))
        bp.phase = PH_FURNISH
        for f in range(f0, f1 + 1, 4):
            bp.set(sx + 4, f + 3, sz, self.lamp)
        return box, (sx, sz - 2)

    def ring_rooms(self, y, k, cells, box, front, names, wall=None, stations=None, plain=False, extra=None):
        """A floor round its stair: a passage about the shaft, rooms of these names along the four sides, a door to each."""
        bp = self.bp
        inner = set(cells) - set(rim(cells))
        x0, z0 = min(c[0] for c in box), min(c[1] for c in box)
        x1, z1 = max(c[0] for c in box), max(c[1] for c in box)
        wall = wall or B.INNER_WALL
        a, c_, e, g = x0 - 3, z0 - 3, x1 + 3, z1 + 3               # the partition round the passage
        mx, mz = (x0 + x1) // 2, (z0 + z1) // 2
        bp.phase = PH_WALL
        part = {(x, z) for (x, z) in inner if (x in (a, e) and c_ <= z <= g) or (z in (c_, g) and a <= x <= e)}
        part |= {(x, z) for (x, z) in inner if z in (c_, g) and (x < a or x > e)}
        for (x, z) in part:
            for h in range(1, 4):
                bp.set(x, y + h, z, wall)
        doors = {N_: (front[0], c_), S_: (mx, g), W_: (a, mz), E_: (e, mz)}
        bp.phase = PH_OPEN
        sect = {N_: {(x, z) for (x, z) in inner if z < c_}, S_: {(x, z) for (x, z) in inner if z > g},
                W_: {(x, z) for (x, z) in inner if x < a and c_ < z < g}, E_: {(x, z) for (x, z) in inner if x > e and c_ < z < g}}
        out = []
        for f, nm in zip((N_, E_, S_, W_), names):
            if len(sect[f]) < 6 or not nm:
                continue
            dx, dz = doors[f]
            if (dx, dz) not in part:
                continue
            for h in (1, 2):
                bp.set(dx, y + h, dz, 0)
            n = NEIGH[f]
            q = (dx + n[0], dz + n[1])
            if q not in sect[f]:
                continue
            xs, zs = [c[0] for c in sect[f]], [c[1] for c in sect[f]]
            self.chamber(nm, min(xs), min(zs), max(xs), max(zs), y, [q] + [c for c in (extra or {}).get(f, ()) if c in sect[f]], stations=stations.get(nm) if isinstance(stations, dict) else stations, k=k, cells=sect[f])
            out.append(f)
        lobby = {(x, z) for (x, z) in inner if a < x < e and c_ < z < g and (x, z) not in box}
        if not plain:
            for (x, z) in sorted(lobby)[::9]:
                if bp.blocks.get((x, y + 4, z)):
                    bp.set(x, y + 4, z, self.lamp)
        return out

    def chamber(self, name, x0, z0, x1, z1, y, entries, stations=None, k=0, cells=None, ceil=4, light=True):
        plan = self.room(name, x0, z0, x1, z1, y, entries, stations=stations, k=k, cells=cells, ceil=ceil, light=light)
        if plan is not None:
            self.recs.append((name, y, k, plan))
        return plan

    def hollow(self, cells, y0, y1):
        """Nothing inside there (whatever an earlier wall left)."""
        for (x, z) in set(cells) - set(rim(cells)):
            for y in range(y0, y1 + 1):
                if (self.bp.blocks.get((x, y, z)) or (0,))[0]:
                    self.bp.set(x, y, z, 0)

    def doorway(self, x, z, f=N_, wide=1, high=3, main=True, kind=None):
        """The way in: a door in the middle, open archways beside it."""
        bp = self.bp
        bp.phase = PH_OPEN
        for q in range(-wide, wide + 1):
            for h in range(1, high + 1):
                cx, cz = (x + q, z) if f in (N_, S_) else (x, z + q)
                bp.set(cx, h, cz, 0)
        self._door(x, 1, z, f, main=main)
        if main:
            self.door_x = x
            self.door_at = (x, 1, z)

    def lawn(self, cells, tree=0.0):
        """Open ground of the lot: paving, a tub, a lamp, a bench."""
        bp = self.bp
        bp.phase = PH_FURNISH
        way = self.door_at or (-99, 0, 0)
        for (x, z) in sorted(cells):
            if not self.standable(x, 1, z) or abs(x - way[0]) <= 2 and z <= way[2]:         # (never in the way in)
                continue
            r = self.rr.random()
            if r < 0.012:
                bp.set(x, 1, z, KID["street_light"], K.meta(0, 0))
            elif r < 0.03:
                bp.set(x, 1, z, KID["flower_tub"], K.meta(0, self.rr.randrange(8)))

    def pilasters(self, cells, y0, y1, at, mat=None, kind="pilaster"):
        """Half columns up the outside of a wall, where at(x, z, f) says."""
        self.bp.phase = PH_WALL
        for (x, z), f in rim(cells).items():
            if f < 0 or not at(x, z, f):
                continue
            dx, dz = NEIGH[f]
            if (x + dx, z + dz) in cells:
                continue
            for y in range(y0, y1 + 1):
                if self.bp.blocks.get((x + dx, y, z + dz)) is None and self.bp.blocks.get((x, y, z), (0,))[0]:
                    self.kit(x + dx, y, z + dz, kind, f, mat)

    def beacon(self, x, y, z, h, mat=None):
        for q in range(h):
            self.bp.set(x, y + q, z, mat or b("iron_bars"))
        self.bp.set(x, y + h, z, self.lamp)

    def dome(self, cx, cz, r, y0, h, mat, rib=None, ribs=12, eye=0, glass=None):
        """A shell: every block of it that has the outside beside it."""
        bp = self.bp
        bp.phase = PH_ROOF

        def inside(x, y, z):
            if y < 0:
                return (x - cx) ** 2 + (z - cz) ** 2 <= r * r + r * 0.35
            t = 1.0 - (y / float(h)) ** 2
            return t > 0 and (x - cx) ** 2 + (z - cz) ** 2 <= (r * r + r * 0.35) * t
        for y in range(0, h + 1):
            for (x, z) in disc(cx, cz, r):
                if not inside(x, y, z) or all(inside(x + dx, y + dy, z + dz) for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0))):
                    continue
                if eye and (x - cx) ** 2 + (z - cz) ** 2 <= eye * eye + 0.3 and y > h * 0.6:
                    continue
                m = mat
                if rib is not None or glass is not None:
                    a = (math.atan2(z - cz, x - cx) / math.tau * ribs) % 1.0
                    w = 0.55 / max(1.5, math.hypot(x - cx, z - cz)) * ribs / math.tau * 1.6
                    on = a < w or a > 1.0 - w
                    m = rib if on and rib is not None else glass if glass is not None and not on and y > 0 and y % 5 else mat
                bp.set(x, y0 + y, z, m)
        return y0 + h

    def spire(self, cx, cz, half, y0, h, mat, octagon=True, tip=True, lamp=False):
        """A roof that comes to a point."""
        bp = self.bp
        bp.phase = PH_ROOF
        for y in range(h):
            r = half * (1.0 - y / float(h))
            i = int(round(r))
            cells = chamfer(cx - i, cz - i, cx + i, cz + i, int(i * 0.6)) if octagon else rect(cx - i, cz - i, cx + i, cz + i)
            up = half * (1.0 - (y + 1) / float(h))
            j = int(round(up)) if y + 1 < h else -1
            nxt = (chamfer(cx - j, cz - j, cx + j, cz + j, int(j * 0.6)) if octagon else rect(cx - j, cz - j, cx + j, cz + j)) if j >= 0 else set()
            for c in rim(cells):
                bp.set(c[0], y0 + y, c[1], mat)
            for c in cells - nxt:
                bp.set(c[0], y0 + y, c[1], mat)
        if tip:
            self.kit(cx, y0 + h, cz, "finial", 0)

    def gable(self, x0, x1, z0, z1, y0, mat, along="z", steps=None, end=None):
        """A pitched roof of stairs over a rectangle, its ridge along z (or x)."""
        bp = self.bp
        bp.phase = PH_ROOF
        st = steps or self.steps
        a0, a1 = (x0, x1) if along == "z" else (z0, z1)
        c0, c1 = (z0, z1) if along == "z" else (x0, x1)
        k = 0
        while a0 + k <= a1 - k:
            for u in range(c0, c1 + 1):
                for a, f in ((a0 + k, E_ if along == "z" else S_), (a1 - k, W_ if along == "z" else N_)):
                    c = (a, u) if along == "z" else (u, a)
                    if a0 + k == a1 - k:
                        bp.set(c[0], y0 + k, c[1], mat)
                    else:
                        bp.set(c[0], y0 + k, c[1], st, f)
                if end is not None and u in (c0, c1):
                    for a in range(a0 + k + 1, a1 - k):
                        c = (a, u) if along == "z" else (u, a)
                        bp.set(c[0], y0 + k, c[1], end)
            k += 1
        return y0 + k

    def solid(self, limbs, hollow=None, phase=PH_WALL, keep=None):
        """Limbs filled with blocks, only the skin of them kept: {(x, y, z): block}."""
        cells = {}
        for L in limbs:
            for c in L.cells():
                if 0 <= c[1] < self.headroom - 1 and -1 <= c[0] <= self.w and -2 <= c[2] <= self.d:
                    cells[c] = L.mat
        self.bp.phase = phase
        for (x, y, z), m in cells.items():
            if hollow and all((x + dx, y + dy, z + dz) in cells for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))):
                continue
            if keep is not None and not keep(x, y, z):
                continue
            self.bp.set(x, y, z, m)
        return cells

    # ---------------------------------------------------------------------------------------------- the end of it
    def close(self, floors, height, **extra):
        self.floors, self.storey_h = floors, 4
        self.extra.update({"height": height, "great": self.arch.id})
        self.extra.update(extra)
        if self.quiet:                                             # (nobody walks up twenty flights to a desk)
            q = {y + 1 for y in self.quiet} | {y + 2 for y in self.quiet}
            self.bp.anchors[:] = [a for a in self.bp.anchors if a["kind"] == "door" or a["pos"][1] not in q]


# ================================================================================================ building one
def build(spec, arch):
    """(blueprint, engine) - raises BuildFailed where there is no room."""
    from . import great_builders as GB
    from ..structures.style import style_for
    eng = GB.Builder(spec, arch, style_for(spec.get("culture", "hearth")))
    bp = eng.build()
    furnish(eng, spec)
    return bp, eng


def furnish(eng, spec):
    """The rooms of a great work, dressed as every other room of its people is (interior.py)."""
    from . import interior, works
    from .dress import _Shim
    e = _Shim(eng.bp, spec)
    e.stair_cells, e._fits, e.layout = eng.stair_cells, eng._fits, ()
    rng = random.Random(int(spec.get("seed", 1)) * 7907 + 5)
    n = 0
    # walls finished on the room's side, a ceiling under every slab
    from . import language as L
    bl, ok, st, t = eng.bp.blocks, B.FINISHABLE, e.style.c, e.tier
    for (name, y, k, plan) in eng.recs:
        fin = interior.wall_finish(e, name)
        ceil = "panels" if name in interior.WET and e.tech > 0.6 else L.CEILS[st][t] if name not in interior.RAW else None
        cells = {c for c, v in plan.cells.items() if v in ("free", "res", "used")}
        for (x, z) in cells:
            if fin:
                for f, (dx, dz) in enumerate(NEIGH):
                    if (x + dx, z + dz) in cells:
                        continue
                    for h in (1, 2, 3):
                        v = bl.get((x + dx, y + h, z + dz))
                        if v and v[0] and ok[v[0]] and v[1] == 0:
                            bl[(x + dx, y + h, z + dz)] = (v[0], K.finish((f + 2) & 3, fin, h - 1), v[2])
            if ceil:
                v = bl.get((x, y + 4, z))
                if v and v[0] and ok[v[0]] and v[1] == 0:
                    bl[(x, y + 4, z)] = (v[0], K.ceiling(ceil), v[2])
    for (name, y, k, plan) in eng.recs:
        if n >= 26 or y in eng.quiet and rng.random() < 0.6:
            continue
        cells = {c for c, v in plan.cells.items() if v in ("free", "res", "used")}
        if len(cells) >= 70:
            works.about(interior.Room(e, rng, k, y, plan, name, cells))
        if len(cells) >= 6:
            interior._dress_room(e, rng, k, y, plan, name, cells)
            n += 1


assert BuildFailed and PH_FLOOR and S_ and W_ and E_

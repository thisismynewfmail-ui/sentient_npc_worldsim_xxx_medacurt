"""Prototype infrastructure for generator v2 (scratch only, never imported by the repo).

Dense blueprint storage: array('H') ids + bytearray meta over the plan's bounding box, UNDEF (0xFFFF) = the land's own.
Index: ((x - X0) * NZ + (z - Z0)) * NY + (y - Y0)  (a column's y-run is contiguous: compiled per chunk by slices).
"""
import array
import math
import sys

REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt"
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from sentient.world import blocks as B          # noqa: E402

UNDEF = 0xFFFF
AIR = 0
DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Grid:
    __slots__ = ("x0", "z0", "y0", "nx", "nz", "ny", "ids", "meta")

    def __init__(self, x0, x1, z0, z1, y0, y1):
        self.x0, self.z0, self.y0 = x0, z0, y0
        self.nx, self.nz, self.ny = x1 - x0 + 1, z1 - z0 + 1, y1 - y0 + 1
        n = self.nx * self.nz * self.ny
        self.ids = array.array("H", [UNDEF]) * n
        self.meta = bytearray(n)

    def idx(self, x, y, z):
        i, k, j = x - self.x0, z - self.z0, y - self.y0
        if 0 <= i < self.nx and 0 <= k < self.nz and 0 <= j < self.ny:
            return (i * self.nz + k) * self.ny + j
        return -1

    def get(self, x, y, z):
        i = self.idx(x, y, z)
        if i < 0:
            return None
        v = self.ids[i]
        return None if v == UNDEF else v

    def get_meta(self, x, y, z):
        i = self.idx(x, y, z)
        return self.meta[i] if i >= 0 else 0

    def defined(self, x, y, z):
        i = self.idx(x, y, z)
        return i >= 0 and self.ids[i] != UNDEF

    def set(self, x, y, z, bid, meta=0):
        i = self.idx(x, y, z)
        if i < 0:
            raise IndexError("outside the plan box: %r" % ((x, y, z),))
        self.ids[i] = bid
        self.meta[i] = meta & 255

    def clear(self, x, y, z):
        i = self.idx(x, y, z)
        if i >= 0:
            self.ids[i] = UNDEF
            self.meta[i] = 0

    def count_defined(self):
        return len(self.ids) - self.ids.count(UNDEF)


class BView:
    """dict-like view so v1's surface methods (self.b[p] = (bid, meta), get, in, pop) run unchanged."""

    def __init__(self, g):
        self.g = g

    def __getitem__(self, p):
        v = self.g.get(*p)
        if v is None:
            raise KeyError(p)
        return (v, self.g.get_meta(*p))

    def get(self, p, default=None):
        v = self.g.get(*p)
        return default if v is None else (v, self.g.get_meta(*p))

    def __setitem__(self, p, v):
        self.g.set(p[0], p[1], p[2], int(v[0]), int(v[1]))

    def __contains__(self, p):
        return self.g.defined(*p)

    def pop(self, p, default=None):
        v = self.get(p)
        if v is None:
            return default
        self.g.clear(*p)
        return v


class OpenView:
    """v1's `open` set: a cell the blueprint made AIR."""

    def __init__(self, g):
        self.g = g

    def __contains__(self, p):
        return self.g.get(*p) == AIR

    def add(self, p):
        pass

    def discard(self, p):
        pass


# ---------------------------------------------------------------------------------------------------- spans (shapes)
def box(x0, z0, x1, z1, y0, y1):
    return {(x, z): (y0, y1) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def disc_cells(cx, cz, r):
    """cells whose centre is within r of (cx, cz) (cx, cz real: a cell (x, z) has its centre at x + 0.5)."""
    out = []
    for x in range(int(math.floor(cx - r)) - 1, int(math.ceil(cx + r)) + 2):
        for z in range(int(math.floor(cz - r)) - 1, int(math.ceil(cz + r)) + 2):
            if (x + 0.5 - cx) ** 2 + (z + 0.5 - cz) ** 2 <= r * r:
                out.append((x, z))
    return out


def dome(cx, cz, r, y0, h_wall, h_dome):
    """a round hall: walls h_wall high, a dome rising h_dome more at the centre (cx, cz real)."""
    out = {}
    for (x, z) in disc_cells(cx, cz, r):
        d = math.hypot(x + 0.5 - cx, z + 0.5 - cz) / r
        top = y0 + h_wall - 1 + int(round(h_dome * math.sqrt(max(0.0, 1.0 - d * d))))
        out[(x, z)] = (y0, top)
    return out


def annulus(cx, cz, r0, r1, y0, h_side, h_mid):
    """a ring gallery between radii r0..r1, a barrel vault: h_side at its walls, h_mid on its centre line."""
    out = {}
    rm, hw = (r0 + r1) / 2.0, (r1 - r0) / 2.0
    for (x, z) in disc_cells(cx, cz, r1):
        d = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
        if d < r0:
            continue
        t = (d - rm) / max(0.5, hw)
        top = y0 + h_side - 1 + int(round((h_mid - h_side) * max(0.0, 1.0 - t * t)))
        out[(x, z)] = (y0, top)
    return out


def vault(x0, z0, x1, z1, y0, h_side, h_mid, axis="x"):
    """a long hall with a barrel vault along `axis` (the vault rises across the other axis)."""
    out = {}
    if axis == "x":
        lo, hi = z0, z1
    else:
        lo, hi = x0, x1
    mid, hw = (lo + hi) / 2.0, max(0.5, (hi - lo) / 2.0 + 0.5)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            c = z if axis == "x" else x
            t = (c - mid) / hw
            top = y0 + h_side - 1 + int(round((h_mid - h_side) * max(0.0, 1.0 - t * t)))
            out[(x, z)] = (y0, top)
    return out


def union(*spans):
    out = {}
    for sp in spans:
        for k, (a, b) in sp.items():
            if k in out:
                c, d = out[k]
                out[k] = (min(a, c), max(b, d))
            else:
                out[k] = (a, b)
    return out


def minus(sp, cells):
    cells = set(cells)
    return {k: v for k, v in sp.items() if k not in cells}

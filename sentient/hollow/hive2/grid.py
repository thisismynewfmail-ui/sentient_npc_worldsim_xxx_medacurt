"""The dense blueprint of a v2 hive and the shapes its halls are cut from (layout.md 14.2-14.3).

A Grid covers a static local box: `ids` is an array('H') of block ids (2 B a cell), `meta` a bytearray (1 B a cell), and
UNDEF (0xFFFF) marks a cell the plan leaves to the land (never written by the stamp).  A column's y-run is contiguous:

    index(x, y, z) = ((x - x0) * nz + (z - z0)) * ny + (y - y0)

so the stamp compiles it into per-chunk column runs by slices (stamp.compile_hive2).  BView and OpenView give v1's frozen
surface methods (hive_gen._Hive: `self.b[p] = (bid, meta)`, `get`, `in`, `pop`, `self.open`) the dense grid unchanged.

Shapes are {(x, z): (y0, y1)} spans of interior cells (y0..y1 inclusive); a cell (x, z) has its centre at (x + 0.5,
z + 0.5), so round shapes are discs of cell centres round a real point and a rotation of the hive about the core's centre
(30.0, 30.0) maps them onto themselves.
"""
import array
import math

UNDEF = 0xFFFF
AIR = 0
DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


class Grid:
    __slots__ = ("x0", "z0", "y0", "nx", "nz", "ny", "ids", "meta")

    def __init__(self, x0, x1, z0, z1, y0, y1, _empty=False):
        self.x0, self.z0, self.y0 = x0, z0, y0
        self.nx, self.nz, self.ny = x1 - x0 + 1, z1 - z0 + 1, y1 - y0 + 1
        if _empty:
            self.ids, self.meta = None, None
            return
        n = self.nx * self.nz * self.ny
        self.ids = array.array("H", [UNDEF]) * n
        self.meta = bytearray(n)

    @property
    def box(self):
        """(x0, y0, z0, x1, y1, z1), inclusive."""
        return (self.x0, self.y0, self.z0, self.x0 + self.nx - 1, self.y0 + self.ny - 1, self.z0 + self.nz - 1)

    def copy(self):
        g = Grid(self.x0, self.x0 + self.nx - 1, self.z0, self.z0 + self.nz - 1, self.y0, self.y0 + self.ny - 1, _empty=True)
        g.ids = array.array("H", self.ids)
        g.meta = bytearray(self.meta)
        return g

    def idx(self, x, y, z):
        i, k, j = x - self.x0, z - self.z0, y - self.y0
        if 0 <= i < self.nx and 0 <= k < self.nz and 0 <= j < self.ny:
            return (i * self.nz + k) * self.ny + j
        return -1

    def get(self, x, y, z):
        """The block id the plan puts here, or None (the land's own, or outside the box)."""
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
            raise IndexError("outside the plan's box: %r" % ((x, y, z),))
        self.ids[i] = bid
        self.meta[i] = meta & 255

    def clear(self, x, y, z):
        i = self.idx(x, y, z)
        if i >= 0:
            self.ids[i] = UNDEF
            self.meta[i] = 0

    def count_defined(self):
        return len(self.ids) - self.ids.count(UNDEF)

    def column(self, x, z):
        """(base index, ids slice) of the column (x, z) - a copy (array slices are copies)."""
        base = ((x - self.x0) * self.nz + (z - self.z0)) * self.ny
        return base, self.ids[base:base + self.ny]


class BView:
    """A dict-like view of the grid, so v1's surface methods (self.b[p] = (bid, meta), get, in, pop) run unchanged."""

    __slots__ = ("g",)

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
    """v1's `open` set over the grid: a cell is open iff the plan made it AIR (add/discard are kept by the grid itself)."""

    __slots__ = ("g",)

    def __init__(self, g):
        self.g = g

    def __contains__(self, p):
        return self.g.get(*p) == AIR

    def add(self, p):
        pass

    def discard(self, p):
        pass


# ---------------------------------------------------------------------------------------------------------- shapes
def box(x0, z0, x1, z1, y0, y1):
    """A box of interior cells (inclusive)."""
    return {(x, z): (y0, y1) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)}


def disc_cells(cx, cz, r):
    """Cells whose centre is within r of the real point (cx, cz), in (x, z) order."""
    out = []
    for x in range(int(math.floor(cx - r)) - 1, int(math.ceil(cx + r)) + 2):
        for z in range(int(math.floor(cz - r)) - 1, int(math.ceil(cz + r)) + 2):
            if (x + 0.5 - cx) ** 2 + (z + 0.5 - cz) ** 2 <= r * r:
                out.append((x, z))
    return out


def dome(cx, cz, r, y0, h_wall, h_dome):
    """A round hall: walls h_wall high, a dome rising h_dome more at the centre."""
    out = {}
    for (x, z) in disc_cells(cx, cz, r):
        d = math.hypot(x + 0.5 - cx, z + 0.5 - cz) / r
        out[(x, z)] = (y0, y0 + h_wall - 1 + int(round(h_dome * math.sqrt(max(0.0, 1.0 - d * d)))))
    return out


def annulus(cx, cz, r0, r1, y0, h_side, h_mid):
    """A ring gallery between radii r0..r1 under a barrel vault: h_side high at its walls, h_mid on its centre line."""
    out = {}
    rm, hw = (r0 + r1) / 2.0, (r1 - r0) / 2.0
    for (x, z) in disc_cells(cx, cz, r1):
        d = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
        if d < r0:
            continue
        t = (d - rm) / max(0.5, hw)
        out[(x, z)] = (y0, y0 + h_side - 1 + int(round((h_mid - h_side) * max(0.0, 1.0 - t * t))))
    return out


def vault(x0, z0, x1, z1, y0, h_side, h_mid, axis="x"):
    """A long hall under a barrel vault along `axis` (it rises across the other axis): h_side at its walls, h_mid on its
    centre line."""
    out = {}
    lo, hi = (z0, z1) if axis == "x" else (x0, x1)
    mid, hw = (lo + hi) / 2.0, max(0.5, (hi - lo) / 2.0 + 0.5)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            t = ((z if axis == "x" else x) - mid) / hw
            out[(x, z)] = (y0, y0 + h_side - 1 + int(round((h_mid - h_side) * max(0.0, 1.0 - t * t))))
    return out


def union(*spans):
    """Several spans as one (a column in two keeps the lowest floor and the highest top)."""
    out = {}
    for sp in spans:
        for k, (a, b) in sp.items():
            if k in out:
                c, d = out[k]
                out[k] = (min(a, c), max(b, d))
            else:
                out[k] = (a, b)
    return out

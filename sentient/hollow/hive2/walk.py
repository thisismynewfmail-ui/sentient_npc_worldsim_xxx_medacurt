"""nav.py's own moves over a dense plan (the build's reach: the coverage pass, spawn points, the portal graph).

The world is the plan as the stamp leaves it on flat land: the grid's cells, else the core/skirt column rule (v1's
columns: a seven-block fill under the core and the terraced skirt, cleared air above), else the land - stone at y <= 0,
air above.  `overlay` (cell -> (bid, meta)) puts devices' parts over the grid (the stamp's view of a hive with them).
"""
import collections

from ...ai import nav
from ...world import blocks as B
from .grid import UNDEF

STONE, DIRT = B.bid("stone"), B.bid("dirt")
SURF_BOX = (-10, 69)          # above ground the walkers stay near the compound (the land beyond is all alike)


class _AllLoaded(dict):
    def get(self, k, d=None):
        return True


class World:
    """Answers nav.py's world.get / get_meta for a plan (and gives it its per-chunk cache)."""

    def __init__(self, grid, columns, ymax=20, overlay=None, shut=()):
        self.g = grid
        self.cols = columns
        self.ymax = ymax
        self.overlay = overlay or None
        self.shut = set(shut)
        self.nav_cache = {}
        self.chunks = _AllLoaded()

    def cell(self, x, y, z):
        if self.shut and (x, y, z) in self.shut:
            return (B.HOLLOW_BARS, 0)
        if self.overlay is not None:
            v = self.overlay.get((x, y, z))
            if v is not None:
                return v
        g = self.g
        i = g.idx(x, y, z)
        if i >= 0:
            v = g.ids[i]
            if v != UNDEF:
                return (v, g.meta[i])
        c = self.cols.get((x, z))
        if c is not None:
            fill_to, clear_from, top = c
            if fill_to - 6 <= y <= fill_to:
                return (top if y == fill_to else DIRT, 0)
            if clear_from <= y <= self.ymax:
                return (0, 0)
        return (STONE, 0) if y <= 0 else (0, 0)

    def get(self, x, y, z):
        return self.cell(x, y, z)[0]

    def get_meta(self, x, y, z):
        return self.cell(x, y, z)[1]


def in_box(box):
    """The walkers' bounds: any cell of the grid's box below the surface; near the compound above it."""
    X0, X1, Z0, Z1 = box
    s0, s1 = SURF_BOX

    def ok(x, y, z):
        if y >= 1:
            return s0 <= x <= s1 and s0 <= z <= s1
        return X0 <= x <= X1 and Z0 <= z <= Z1
    return ok


def nav_reach(world, start, allow, keys=True, edges=None):
    """Every feet cell reachable from start by PathSearch's own moves (the same node test, rise, stairs, hop, drop,
    headroom, column and door rules as nav.PathSearch.step; no ladders or water in a hive).  {cell: (surface, how)},
    how '' / 'hop' / 'drop'; every move made goes into `edges` ({to: [from, ...]}) when given."""
    ok0 = nav.node_ok(world, *start)
    if not ok0:
        return {}
    seen = {start: (ok0[0], "")}
    dq = collections.deque([start])
    SHAPE, FURN, CONT, STAT = B.SHAPE, B.FURNITURE, B.CONTAINER, B.IS_STATION
    while dq:
        cur = dq.popleft()
        x, y, z = cur
        s_cur = seen[cur][0]
        for (dx, dz, _base) in nav._DIRS8:
            nx, nz = x + dx, z + dz
            diag = dx != 0 and dz != 0
            for ny in (y, y + 1, y - 1, y - 2, y - 3):
                ok = nav.node_ok(world, nx, ny, nz)
                if not ok:
                    continue
                if not allow(nx, ny, nz):
                    break                   # (nav takes the first standable cell; outside the bounds: not this way)
                s_n, hr = ok
                rise = s_n - s_cur
                how = ""
                if rise > nav.STEP + 1e-6:
                    if rise <= 1.0 + 1e-6 and not diag:
                        sb = world.get(nx, ny - 1, nz)
                        sm = world.get_meta(nx, ny - 1, nz)
                        if not (sb and SHAPE[sb] == "stairs" and (sm & 3) == nav._FACE.get((dx, dz)) and not (sm & 4)):
                            if not sb or SHAPE[sb] not in ("cube", "farmland") or FURN[sb] or CONT[sb] or STAT[sb]:
                                continue
                            how = "hop"
                    else:
                        continue
                if rise < -3.2:
                    continue
                if rise < -1.2:
                    how = "drop"
                need = nav.DUCK_H if hr < nav.STAND_H else nav.STAND_H
                if rise < -0.1 and not nav.column_clear(world, nx, nz, s_n, s_cur + need - 0.05):
                    continue
                if rise > 0 and nav.headroom(world, x, y, z, s_cur) < rise + need - 0.05:
                    continue
                if diag:
                    ok1 = nav.node_ok(world, x + dx, ny, z) or nav.node_ok(world, x + dx, y, z)
                    ok2 = nav.node_ok(world, x, ny, z + dz) or nav.node_ok(world, x, y, z + dz)
                    if not ok1 or not ok2 or abs(rise) > 0.1:
                        continue
                bf = world.get(nx, ny, nz)
                if bf and SHAPE[bf] == "door" and world.get_meta(nx, ny, nz) & B.DOOR_LOCKED and not keys:
                    continue
                nk = (nx, ny, nz)
                if edges is not None:
                    edges.setdefault(nk, []).append(cur)
                if nk not in seen:
                    seen[nk] = (s_n, how)
                    dq.append(nk)
                break
    return seen

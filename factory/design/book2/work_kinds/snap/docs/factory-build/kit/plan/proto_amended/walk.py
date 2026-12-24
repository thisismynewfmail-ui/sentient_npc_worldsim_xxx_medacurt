"""nav.py's own moves and walkcheck's moves over a dense plan (the v2 test's walkers, prototyped)."""
import collections
import heapq

from grid import B, UNDEF, AIR
from sentient.ai import nav

STONE, DIRT = B.bid("stone"), B.bid("dirt")


class _AllLoaded(dict):
    def get(self, k, d=None):
        return True


class World:
    """The plan as the stamp would leave it on flat land: blueprint cells, else the core/skirt column rule, else stone
    at y <= 0 and air above.  Gives nav its per-chunk cache (node_ok is called millions of times)."""

    def __init__(self, plan, doors_shut=()):
        self.g = plan["grid"]
        self.cols = plan["columns"]
        self.ymax = plan["y_max"]
        self.shut = set(doors_shut)
        self.nav_cache = {}
        self.chunks = _AllLoaded()

    def cell(self, x, y, z):
        if self.shut and (x, y, z) in self.shut:
            return (B.HOLLOW_BARS, 0)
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


def nav_reach(world, start, box, keys=True, edges=None):
    """Every feet cell reachable from start by PathSearch's own moves (tests/test_hive_gen.py nav_reach, bounds as a
    parameter)."""
    X0, X1, Z0, Z1 = box
    ok0 = nav.node_ok(world, *start)
    if not ok0:
        return {}
    seen = {start: (ok0[0], "")}
    dq = collections.deque([start])
    while dq:
        cur = dq.popleft()
        x, y, z = cur
        s_cur = seen[cur][0]
        for (dx, dz, _base) in nav._DIRS8:
            nx, nz = x + dx, z + dz
            if not (X0 <= nx <= X1 and Z0 <= nz <= Z1):
                continue
            diag = dx != 0 and dz != 0
            for ny in (y, y + 1, y - 1, y - 2, y - 3):
                ok = nav.node_ok(world, nx, ny, nz)
                if not ok:
                    continue
                s_n, hr = ok
                rise = s_n - s_cur
                how = ""
                if rise > nav.STEP + 1e-6:
                    if rise <= 1.0 + 1e-6 and not diag:
                        sb = world.get(nx, ny - 1, nz)
                        sm = world.get_meta(nx, ny - 1, nz)
                        if not (sb and B.SHAPE[sb] == "stairs" and (sm & 3) == nav._FACE.get((dx, dz)) and not (sm & 4)):
                            if not sb or B.SHAPE[sb] not in ("cube", "farmland") or B.FURNITURE[sb] or B.CONTAINER[sb] \
                                    or B.IS_STATION[sb]:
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
                if bf and B.SHAPE[bf] == "door" and world.get_meta(nx, ny, nz) & B.DOOR_LOCKED and not keys:
                    continue
                nk = (nx, ny, nz)
                if edges is not None:
                    edges.setdefault(nk, []).append(cur)
                if nk not in seen:
                    seen[nk] = (s_n, how)
                    dq.append(nk)
                break
    return seen


def back_reach(edges, goal):
    seen = {goal}
    dq = collections.deque([goal])
    while dq:
        c = dq.popleft()
        for p in edges.get(c, ()):
            if p not in seen:
                seen.add(p)
                dq.append(p)
    return seen


# ----------------------------------------------------------------------------------------------------- walkcheck's
def _passable(bid):
    if bid == 0:
        return True
    if not B.SOLID[bid]:
        return True
    return B.SHAPE[bid] in ("door", "carpet", "layer", "gate")


def _support(bid):
    return bid != 0 and B.SOLID[bid] and B.SHAPE[bid] not in ("door", "carpet", "layer", "fence", "wall", "pane", "gate")


def wc_reach(world, start, box, ylo, yhi):
    """tests/walkcheck.py reach() over the same world (4 neighbours, stairs facing the move with two clear over the
    climber, drops 1-2, every door passable)."""
    X0, X1, Z0, Z1 = box
    get = world.get
    gm = world.get_meta

    def st(x, y, z):
        return _passable(get(x, y, z)) and _passable(get(x, y + 1, z)) and _support(get(x, y - 1, z))

    seen = {start}
    dq = collections.deque([start])
    while dq:
        x, y, z = dq.popleft()
        for f, (dx, dz) in enumerate(B.DIRS):
            nx, nz = x + dx, z + dz
            if not (X0 <= nx <= X1 and Z0 <= nz <= Z1):
                continue
            cands = []
            if st(nx, y, nz):
                cands.append((nx, y, nz))
            b0 = get(nx, y, nz)
            if b0 and B.SHAPE[b0] == "stairs" and (gm(nx, y, nz) & 3) == f and st(nx, y + 1, nz) and _passable(get(x, y + 2, z)):
                cands.append((nx, y + 1, nz))
            for dy in (1, 2):
                if st(nx, y - dy, nz) and all(_passable(get(nx, y - k, nz)) for k in range(0, dy)):
                    cands.append((nx, y - dy, nz))
                    break
            for c in cands:
                if c not in seen and ylo <= c[1] <= yhi:
                    seen.add(c)
                    dq.append(c)
    return seen, st


# ----------------------------------------------------------------------------------------------------- light
def light_map(world, cells_lo, cells_hi):
    """Block light as the browser floods it: each emitter its own level, one less per step through anything not opaque."""
    g = world.g
    level = {}
    heap = []
    LIGHT, OPAQUE = B.LIGHT, B.OPAQUE
    x0, z0, y0, nz, ny = g.x0, g.z0, g.y0, g.nz, g.ny
    ids = g.ids
    for i, v in enumerate(ids):
        if v != UNDEF and v and LIGHT[v]:
            j = i % ny
            k = (i // ny) % nz
            ii = i // (ny * nz)
            p = (ii + x0, j + y0, k + z0)
            level[p] = LIGHT[v]
            heap.append((-LIGHT[v], p))
    heapq.heapify(heap)
    lo, hi = cells_lo, cells_hi
    while heap:
        nl, p = heapq.heappop(heap)
        lv = -nl
        if level.get(p, 0) != lv or lv <= 1:
            continue
        x, y, z = p
        for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
            if not (lo[0] <= q[0] <= hi[0] and lo[1] <= q[1] <= hi[1] and lo[2] <= q[2] <= hi[2]):
                continue
            bid = world.get(*q)
            if bid and OPAQUE[bid]:
                continue
            if lv - 1 > level.get(q, 0):
                level[q] = lv - 1
                heapq.heappush(heap, (-(lv - 1), q))
    return level

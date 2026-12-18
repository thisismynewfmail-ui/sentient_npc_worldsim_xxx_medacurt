"""Walkers over a dense hive plan (generator v2): nav.py's own moves, walkcheck's moves, the reverse walk, the browser's
light flood.  The v1 test (test_hive_gen.py) keeps its own copies over v1's dict blueprint; these are the same rules over
a hive2 Grid (sentient/hollow/hive2/grid.py), seen through hive2.walk.World (the plan as the stamp leaves it on flat land).

How the two walkers differ (as in v1): walkcheck moves only to the four neighbours, climbs only stairs facing the move
with two clear blocks over the climber, drops at most two and checks no headroom; nav.py also moves diagonally on the
level, hops up a one-block ledge onto a plain cube, drops up to three, and needs 1.75 + the rise over every step.
"""
import collections
import heapq
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from sentient.ai import nav                                   # noqa: E402
from sentient.world import blocks as B                        # noqa: E402
from sentient.hollow.hive2.walk import World, in_box          # noqa: E402,F401


def nav_reach(world, start, allow, keys=True, edges=None):
    """Every feet cell reachable from start by PathSearch's own moves (nav.py: the same node test, rise, stairs, hop,
    drop, headroom, column and door rules).  allow(x, y, z): the walkers' bounds (the first standable cell nav would take
    outside them ends that way).  {cell: (surface, how)}, how '' / 'hop' / 'drop'; moves into `edges` ({to: [from]})."""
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
            diag = dx != 0 and dz != 0
            for ny in (y, y + 1, y - 1, y - 2, y - 3):
                ok = nav.node_ok(world, nx, ny, nz)
                if not ok:
                    continue
                if not allow(nx, ny, nz):
                    break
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
    """Every cell from which `goal` can be reached, over the moves nav_reach recorded."""
    seen = {goal}
    dq = collections.deque([goal])
    while dq:
        c = dq.popleft()
        for p in edges.get(c, ()):
            if p not in seen:
                seen.add(p)
                dq.append(p)
    return seen


def _passable(bid):
    return bid == 0 or not B.SOLID[bid] or B.SHAPE[bid] in ("door", "carpet", "layer", "gate")


def _support(bid):
    return bid != 0 and B.SOLID[bid] and B.SHAPE[bid] not in ("door", "carpet", "layer", "fence", "wall", "pane", "gate")


def wc_reach(world, start, allow, ylo=-60, yhi=30):
    """tests/walkcheck.py's reach() over the same world: 4 neighbours, stairs facing the move with two clear over the
    climber, drops 1-2, every door passable.  Returns (reached set, st) - st(x, y, z) its standing test."""
    get, gm = world.get, world.get_meta

    def st(x, y, z):
        return _passable(get(x, y, z)) and _passable(get(x, y + 1, z)) and _support(get(x, y - 1, z))

    seen = {start}
    dq = collections.deque([start])
    while dq:
        x, y, z = dq.popleft()
        for f, (dx, dz) in enumerate(B.DIRS):
            nx, nz = x + dx, z + dz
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
                if c not in seen and ylo <= c[1] <= yhi and allow(*c):
                    seen.add(c)
                    dq.append(c)
    return seen, st


_LIT = [0] * 65536
for _b in range(1, B.NUM_BLOCKS):
    _LIT[_b] = B.LIGHT[_b]


def light_map(grid, world, lo, hi):
    """Block light as the browser floods it (mesher_worker.js): each emitter its own level, one less per step through
    anything that isn't opaque.  Emitters: the grid's light blocks (the world's overlay over it)."""
    level = {}
    heap = []
    LIGHT, OPAQUE = B.LIGHT, B.OPAQUE
    g = grid
    nz, ny = g.nz, g.ny
    lit = _LIT
    for i in [i for i, v in enumerate(g.ids) if lit[v]]:
        p = (i // (ny * nz) + g.x0, i % ny + g.y0, (i // ny) % nz + g.z0)
        lv = LIGHT[world.get(*p)]
        if lv:
            level[p] = lv
            heap.append((-lv, p))
    for p, (v, _m) in (world.overlay or {}).items():
        if v and LIGHT[v] and level.get(p, 0) < LIGHT[v]:
            level[p] = LIGHT[v]
            heap.append((-LIGHT[v], p))
    heapq.heapify(heap)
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


class Keys:
    """A PathSearch cost function for one of the hive's own people: no extra cost, the key to its seal-doors."""

    def __call__(self, x, y, z):
        return 0.0

    def keys(self, x, y, z):
        return True

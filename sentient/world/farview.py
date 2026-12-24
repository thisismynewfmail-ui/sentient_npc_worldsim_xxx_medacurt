"""The land as it looks from afar (docs/generation4.md "The horizon"): what the browser draws beyond the chunks it holds.

Pure functions of a generator's context, so they run in the same worker processes that make the chunks (gen.worker_far):

    land(ctx, lv, tx, tz)       one tile of ground - its heights, what it is made of, its water - and what stands on it: every
                                tree where the chunk will really have it, the titans, the dead things of the blight, the ruins
    town(ctx, tid, overrides)   one town as it is now: each of its buildings cut down to a few boxes, its walls, its street trees

A box is (x, y, z, w, h, d, flags, block): half blocks, x and z from the tile's corner (or the town's middle), the block whose
texture gives it its colour, flags WINDOWS (0..15, how much of its face is glass) and GLOW (it gives light by itself).
Everything goes to the browser packed (web/js/far/): '<hHhBBBBH', twelve bytes a box.
"""
import math
import random
import struct

from ..core.rng import hash64
from . import blocks as B
from .worldmap import BIOMES, SEA
from ..build.blueprint import rotate_xz

WATER = SEA - 1
SIZE = (128, 256)               # blocks along the side of a tile of level 0 and 1
STEP = (4, 8)                   # blocks between two of its corners
N = 33                          # corners along a side
GLOW = 16
SHARE = (1.0, 0.012)            # level 1 shows of a dense wood only as many trees as this (a share of all columns), each wider
MAGIC_LAND, MAGIC_TOWN = b"FAR1", b"FAR2"
b = B.bid
GRASS, DIRT, SAND, STONE = b("grass"), b("dirt"), b("sand"), b("stone")
ROADS = {"asphalt": b("asphalt"), "cobble_road": b("cobble_road"), "gravel": b("gravel"), "path": b("path")}


PILLAR = ("column", "post", "pilaster", "buttress", "arch_left", "arch_right", "pinnacle", "stepped_plinth")


def _mass():
    """What of a block counts from afar: 0 nothing, 1 a mass with its colour, 2 glass, 3 a mass without a colour of its own (kit pieces), 4 a
    pillar: thin, but something stands on it."""
    out = bytearray(len(B.BLOCKS))
    for q in B.BLOCKS:
        i, n, sh = q["id"], q["name"], q["shape"]
        if sh == "none" or sh == "liquid":
            continue
        if sh == "kit":
            t = q["tags"]
            out[i] = 4 if q.get("kit") in PILLAR else 2 if q.get("kit", "").startswith("window") and q.get("kit") != "window_box" else 3 if "build" in t or "awning" in t or "civic" in t else 0
        elif "leaves" in n:
            out[i] = 1
        elif "glass" in n or "pane" in n:
            out[i] = 2 if "stand" not in n else 0
        elif sh in ("cube", "slab", "stairs", "station") and q["solid"]:
            out[i] = 1
        elif sh in ("wall", "fence", "post", "lamp_post") or n in ("iron_post", "scaffold"):
            out[i] = 4
    return out


MASS = _mass()
LEAF = frozenset(q["id"] for q in B.BLOCKS if "leaves" in q["name"])
LOGS = frozenset(B.LOG.values())
COLOR = [tuple(q["color"] or (128, 128, 128)) for q in B.BLOCKS]


def grounds():
    """What each biome's ground is made of, seen from far away: {biome: (surface, side)}."""
    from . import terrain2 as T2
    return {n: (s[0], s[1]) for n, s in T2.SURF.items()}


# ================================================================================================ a thing as a few boxes
def boxes(cells, s, floor=None):
    """cells: {(x, y, z): block id} -> [(x, y, z, w, h, d, windows 0..15, block id)] in whole blocks: cut into cubes of s blocks,
    hollows that cannot be seen filled, cubes that look alike joined.  floor: nothing below this is wanted."""
    mass = MASS
    vox = {}
    lo, hi = [10 ** 9] * 3, [-10 ** 9] * 3
    for (x, y, z), bid in cells.items():
        if not mass[bid] or floor is not None and y < floor:
            continue
        k = (x // s, y // s, z // s)
        vox[k] = vox.get(k, 0) + (5 if mass[bid] == 4 else 1)
        if x < lo[0]:
            lo[0] = x
        if x > hi[0]:
            hi[0] = x
        if y < lo[1]:
            lo[1] = y
        if y > hi[1]:
            hi[1] = y
        if z < lo[2]:
            lo[2] = z
        if z > hi[2]:
            hi[2] = z
    need = (1, 1, 2, 5, 10)[min(s, 4)]
    full = {k for k, n in vox.items() if n >= need}
    if not full:
        return []
    # nothing hangs in the air: what is not joined to the foot of the thing gets a leg to stand on, down to whatever is below it
    base = min(k[1] for k in full)
    held, stack = set(), [k for k in full if k[1] <= base + 1]
    held.update(stack)
    rest = full - held
    while True:
        while stack:
            i, j, k = stack.pop()
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for dk in (-1, 0, 1):
                        q = (i + di, j + dj, k + dk)
                        if q in rest:
                            rest.discard(q)
                            held.add(q)
                            stack.append(q)
        if not rest:
            break
        c = min(rest, key=lambda q: (q[1], q[0], q[2]))
        j = c[1] - 1
        while j > base and (c[0], j, c[2]) not in held:
            full.add((c[0], j, c[2]))
            j -= 1
        rest.discard(c)
        held.add(c)
        stack.append(c)
    a = [min(k[i] for k in full) - 1 for i in range(3)]
    e = [max(k[i] for k in full) + 1 for i in range(3)]
    # what can be reached from outside (the ground under it is closed)
    out = set()
    stack = [(a[0], e[1], a[2])]
    out.add(stack[0])
    while stack:
        i, j, k = stack.pop()
        for q in ((i + 1, j, k), (i - 1, j, k), (i, j + 1, k), (i, j - 1, k), (i, j, k + 1), (i, j, k - 1)):
            if q in out or q in full or not (a[0] <= q[0] <= e[0] and a[1] < q[1] <= e[1] and a[2] <= q[2] <= e[2]):
                continue
            out.add(q)
            stack.append(q)
    DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1))
    hull = {}
    for v in full:
        d = [q for q in DIRS if (v[0] + q[0], v[1] + q[1], v[2] + q[2]) in out]
        if d:
            hull[v] = (d, {}, [0, 0])
    # what the outside of each is made of
    for (x, y, z), bid in cells.items():
        m = mass[bid]
        if not m or m >= 3:
            continue
        h = hull.get((x // s, y // s, z // s))
        if h is None:
            continue
        for q in h[0]:
            c = (x + q[0], y + q[1], z + q[2])
            o = cells.get(c, 0)
            if o and mass[o]:
                continue
            if m == 2:
                if not q[1]:
                    h[2][0] += 1
                h[1].setdefault(-bid, 0)
            else:
                h[1][bid] = h[1].get(bid, 0) + 1
                h[2][1] += not q[1]
    total = {}
    for _d, votes, _w in hull.values():
        for i, n in votes.items():
            if i > 0:
                total[i] = total.get(i, 0) + n
    allv = sum(total.values()) or 1
    main = [i for i, n in sorted(total.items(), key=lambda t: (-t[1], t[0]))[:7] if n >= allv * 0.03] or list(total)[:1]

    def near(i):
        c = COLOR[i]
        return min(main, key=lambda q: ((COLOR[q][0] - c[0]) ** 2 + (COLOR[q][1] - c[1]) ** 2 + (COLOR[q][2] - c[2]) ** 2, q))
    kind = {}
    plain = main[0] if main else 0
    for v, (_d, votes, w) in hull.items():
        best = max(((n, -i) for i, n in votes.items() if i > 0), default=None)
        if best is not None and best[0] > 0:
            i = -best[1]
            i = i if i in main or B.LIGHT[i] >= 10 and best[0] >= s else near(i)
        else:
            g = [-i for i in votes if i < 0]
            i = min(g) if g else plain
        win = w[0] * 15 // max(1, w[0] + w[1])
        kind[v] = (i, 0 if win < 2 else 1 if win < 9 else 2, win)
    todo = set(kind)
    res = []

    def same(v, i, wc):
        q = kind.get(v)
        if q is None:
            return v not in out and a[0] < v[0] < e[0] and a[1] < v[1] < e[1] and a[2] < v[2] < e[2]          # (inside: it does not matter)
        return v in todo and q[0] == i and q[1] == wc
    for v in sorted(kind, key=lambda q: (q[1], q[2], q[0])):
        if v not in todo:
            continue
        i, wc, _w = kind[v]
        x0, y0, z0 = v
        x1, y1, z1 = v
        while same((x1 + 1, y0, z0), i, wc):
            x1 += 1
        while all(same((x, y0, z1 + 1), i, wc) for x in range(x0, x1 + 1)):
            z1 += 1
        while all(same((x, y1 + 1, z), i, wc) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)):
            y1 += 1
        # (an end that is all inside shows nothing: cut back)
        ws = nw = 0
        seen = [False] * 6
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    c = (x, y, z)
                    if c in todo:
                        todo.discard(c)
                        ws += kind[c][2]
                        nw += 1
        bx = [max(lo[0], x0 * s), max(lo[1], y0 * s), max(lo[2], z0 * s)]
        be = [min(hi[0] + 1, (x1 + 1) * s), min(hi[1] + 1, (y1 + 1) * s), min(hi[2] + 1, (z1 + 1) * s)]
        if all(be[q] > bx[q] for q in range(3)):
            res.append((bx[0], bx[1], bx[2], be[0] - bx[0], be[1] - bx[1], be[2] - bx[2], ws // max(1, nw), i))
    return res


def pack(out, bxs, ox, oz):
    """Boxes in whole blocks (or halves), packed: from (ox, oz), tall and long ones in pieces."""
    for (x, y, z, w, h, d, win, bid) in bxs:
        x, y, z, w, h, d = (int(round(v * 2)) for v in (x - ox, y, z - oz, w, h, d))
        if w <= 0 or h <= 0 or d <= 0:
            continue
        fl = min(15, int(win)) | (GLOW if B.LIGHT[bid] >= 10 else 0)
        for i in range(0, w, 254):
            for j in range(0, h, 252):
                for k in range(0, d, 254):
                    if -32768 <= x + i <= 32767 and -32768 <= z + k <= 32767 and 0 <= y + j < 65535:
                        out.append(struct.pack("<hHhBBBBH", x + i, y + j, z + k, min(254, w - i), min(252, h - j), min(254, d - k), fl, bid))


# ================================================================================================ trees
def tree_boxes(x, y, z, blocks, wide=1.0):
    """A tree (dx, dy, dz, block, meta)... as its trunk and up to three masses of leaves."""
    lv, lid, wid = {}, {}, {}
    top = foot = 0
    for (dx, dy, dz, bid, _m) in blocks:
        if bid in LEAF:
            q = lv.get(dy)
            if q is None:
                q = lv[dy] = [0, 0, 0]
            q[0] += 1
            q[1] += dx
            q[2] += dz
            lid[bid] = lid.get(bid, 0) + 1
        elif bid in LOGS:
            wid[bid] = wid.get(bid, 0) + 1
            if abs(dx) <= 1 and abs(dz) <= 1 and dy > top:
                top = dy
            foot += dy == 2
    out = []
    two = 2 if foot >= 3 else 1
    if lv:
        leaf = max(lid, key=lambda i: (lid[i], -i))
        ys = sorted(lv)
        lo, hi = ys[0], ys[-1]
        # the first few hanging leaves are no crown
        big = max(q[0] for q in lv.values())
        while lo < hi and lv.get(lo, (0,))[0] < big * 0.16:
            lo += 1
        n = min(3, (hi - lo + 3) // 3)
        for k in range(n):
            a, e = lo + (hi - lo + 1) * k // n, lo + (hi - lo + 1) * (k + 1) // n
            c = [lv[q] for q in range(a, e) if q in lv]
            m = sum(q[0] for q in c)
            if not m:
                continue
            w = max(1.0, math.sqrt(m / float(len(c))) * 1.06) * wide
            out.append((x + 0.5 + sum(q[1] for q in c) / m - w / 2, y + a, z + 0.5 + sum(q[2] for q in c) / m - w / 2, w, e - a, w, 0, leaf))
        top = min(top, lo + 1)
    if wid and top > 0:
        out.append((x, y, z, two, top + 1, two, 0, max(wid, key=lambda i: (wid[i], -i))))
    return out


def _trees3(ctx, lv, x0, z0, size, col, out):
    """The trees of the living world (terrain2._vegetation3), each where it stands."""
    from . import flora, terrain2 as T2
    K = ctx.k3
    giants = []
    for gx in range((x0 - 16) // T2.GIANT_CELL, (x0 + size + 16) // T2.GIANT_CELL + 1):
        for gz in range((z0 - 16) // T2.GIANT_CELL, (z0 + size + 16) // T2.GIANT_CELL + 1):
            g = T2._giant3(ctx, gx, gz)
            if g is not None:
                giants.append(g)
                if x0 <= g[0] < x0 + size and z0 <= g[1] < z0 + size:
                    out += tree_boxes(g[0], g[2] + 1, g[1], flora.tree3(g[3], random.Random(g[5]), g[4], max_t=min(flora.TALLEST3.get(g[3], 30), ctx.top - 8 - g[2])))
    gate = T2.TREE3_GATE if lv == 0 else SHARE[1]
    clear = T2.GIANT_CLEAR ** 2
    near = {}
    for (gx, gz, *_r) in giants:
        near.setdefault((gx >> 4, gz >> 4), []).append((gx, gz))
    fh, k = T2._fh, K["tree"]
    laid = None
    if getattr(ctx, "g4", False):
        from .terrain4 import laid_near
        laid = laid_near(ctx, x0, z0, x0 + size - 1, z0 + size - 1)
    for lx in range(size):
        for lz in range(size):
            x, z = x0 + lx, z0 + lz
            ht = fh(k, x, z)
            if ht >= gate:
                continue
            h, biome, info = col(lx, lz)
            if T2._bad3(info) or h < WATER + 1 or laid is not None and (x, z) in laid:
                continue
            bname = BIOMES[biome]
            wide = 1.0
            if lv:
                share = T2.TREES3.get(bname, (0.0, ()))[0]
                wide = min(1.9, math.sqrt(max(1.0, share / gate)))
            kind, lean = T2._tree3_at(ctx, x, z, lx, lz, h, bname, ht, col)
            if kind is None:
                continue
            if any((gx - x) ** 2 + (gz - z) ** 2 < clear for i in (-1, 0, 1) for j in (-1, 0, 1) for (gx, gz) in near.get(((x >> 4) + i, (z >> 4) + j), ())):
                continue
            if lv == 0 and max(abs(col(lx + 1, lz)[0] - h), abs(col(lx, lz + 1)[0] - h)) > 2:
                continue
            blocks = flora.tree3(kind, random.Random(hash64(ctx.seed, "tree3", x, z)), T2._vigor3(ctx, x, z, h),
                                 max_t=max(8, min(flora.TALLEST3.get(kind, 20), ctx.top - 8 - h)), lean=lean)
            out += tree_boxes(x, h + 1, z, blocks, wide)


def _cells_of(chunks):
    return {((cx << 4) + lx, y, (cz << 4) + lz): bid for (cx, cz), l_ in chunks.items() for (lx, y, lz, bid, _m) in l_ if bid}


def _great(ctx, x0, z0, size, out):
    """The titans, the dead things of the blight, the ruins of the lost age and the lone houses that have their middle on this tile."""
    if getattr(ctx, "g4", False):
        from . import blight4, wild4, wilds4
        for gx in range(x0 // wild4.TITAN_CELL, (x0 + size) // wild4.TITAN_CELL + 1):
            for gz in range(z0 // wild4.TITAN_CELL, (z0 + size) // wild4.TITAN_CELL + 1):
                s = wild4.titan_site(ctx.wm, ctx.seed, ctx.towns, gx, gz)
                if s is not None and x0 <= s[0] < x0 + size and z0 <= s[1] < z0 + size:
                    out += boxes(_cells_of(wild4.titan(ctx, gx, gz)[0]), 3, s[2] - 1)
        for gx in range(x0 // blight4.CELL, (x0 + size) // blight4.CELL + 1):
            for gz in range(z0 // blight4.CELL, (z0 + size) // blight4.CELL + 1):
                s = blight4.site(ctx, gx, gz)
                if s is not None and x0 <= s[0] < x0 + size and z0 <= s[1] < z0 + size:
                    d = blight4.dead_thing(ctx, gx, gz)
                    if d:
                        out += boxes(_cells_of(d[0]), 2, s[2])
        for gx, gz, s in wilds4.near(ctx, x0, z0, x0 + size, z0 + size, 0):
            if x0 <= s[0] < x0 + size and z0 <= s[1] < z0 + size:
                out += boxes(_cells_of(wilds4.standing(ctx, gx, gz)[0]), 2, s[2])
    from . import terrain2 as T2
    if getattr(ctx, "version", 1) >= 2 and not getattr(ctx, "g4", False):
        for rx in range((x0 - 40) // 256, (x0 + size + 40) // 256 + 1):
            for rz in range((z0 - 40) // 256, (z0 + size + 40) // 256 + 1):
                for st in T2._wild_structures(ctx, rx, rz):
                    if x0 <= st["x"] < x0 + size and z0 <= st["z"] < z0 + size:
                        bp = T2._wild_blueprint(ctx, st)
                        out += boxes(_placed(bp, st["x"] - bp.w // 2, st["y"], st["z"] - bp.d // 2, st["rot"]), 2, st["y"] - 1)


# ================================================================================================ the ground
def _town_ground(ctx, x0, z0, size):
    """Of every town of generation 4 that reaches this tile: {cell: (height, block)} of its streets, and its lots."""
    ways, lots = {}, []
    from . import terrain as T1
    for t in ctx.towns:
        R = t["r"] * 1.24 + 46
        if t["x"] + R < x0 or t["x"] - R > x0 + size or t["z"] + R < z0 or t["z"] - R > z0 + size:
            continue
        plan, plots = T1.town_plot_list(ctx, t["id"])
        sy = plan.get("sy")
        for c, mat in plan["streets"].items():
            if x0 <= c[0] <= x0 + size and z0 <= c[1] <= z0 + size:
                m = mat if isinstance(mat, int) else ROADS.get(mat) or (B.BY_NAME[mat] if mat in B.BY_NAME else ROADS["cobble_road"])
                ways[c] = (sy[c] >> 1 if sy else None, m)
        for pl in plots:
            if pl.get("spec") and pl.get("y") is not None and not (pl["x1"] < x0 or pl["x0"] > x0 + size or pl["z1"] < z0 or pl["z0"] > z0 + size):
                lots.append((pl["x0"], pl["z0"], pl["x1"], pl["z1"], pl["y"]))
    return ways, lots


def land(ctx, lv, tx, tz):
    """One tile (see the module's head).  -> bytes: '<4sBBBBiiI' (magic, level, step, corners, 0, x, z, boxes), then heights, biomes,
    water levels (0: dry) as bytes, the blocks of the surface and of the sides as 16 bits, then the boxes."""
    size, step = SIZE[lv], STEP[lv]
    x0, z0 = tx * size, tz * size
    wm = ctx.wm
    memo = {}

    def col(lx, lz):
        c = memo.get((lx, lz))
        if c is None:
            c = memo[(lx, lz)] = wm.column(x0 + lx, z0 + lz)
        return c
    try:
        from . import terrain4 as T4
        ground = T4.ground if hasattr(ctx, "n_patch2") and hasattr(ctx, "geo") else None
    except Exception:
        ground = None
    from . import terrain2 as T2
    ways, lots = _town_ground(ctx, x0, z0, size)
    hs, bs, ws, top, side = bytearray(N * N), bytearray(N * N), bytearray(N * N), [0] * (N * N), [0] * (N * N)
    raw = [[col(i * step, j * step)[0] for j in range(N)] for i in range(N)]
    for i in range(N):
        for j in range(N):
            x, z = x0 + i * step, z0 + j * step
            h, biome, info = col(i * step, j * step)
            bname = BIOMES[biome]
            info = info or {}
            wl = info.get("water")
            wl = int(wl) if wl is not None else WATER if h < WATER else None
            if wl is not None and wl <= h:
                wl = None
            q = [raw[a][e] for a, e in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= a < N and 0 <= e < N]
            drop = max(0, h - min(q)) * (0.7 if step == 4 else 0.45)
            if ground is not None:
                surf, sub, _d, banded, _r, _pa, _pb = ground(ctx, x, z, h, bname, wl, int(drop + 0.5))
                if banded:
                    sub = T4.TERRA_BANDS[(h // 2) % len(T4.TERRA_BANDS)]
            else:
                surf, sub, _d = T2.SURF.get(bname, (GRASS, DIRT, 3))
                if drop >= 3:
                    sub = STONE
            if info.get("ice"):
                surf = sub = b("packed_ice")
            lava = info.get("lava")
            if lava is not None and lava > h:
                surf, h = b("lava"), int(lava)
            road = info.get("road")
            if road is not None and wl is None:
                surf = ROADS.get(wm.roads[road].get("mat"), ROADS["path"])
            w = ways.get((x, z))
            if w is not None:
                surf = w[1]
                if w[0] is not None:
                    h, wl = w[0] - 1, None if wl is None or wl <= w[0] else wl            # (the strips of its street lie on this: town())
            else:
                for (a0, a1, a2, a3, y) in lots:
                    if a0 <= x <= a2 and a1 <= z <= a3:
                        h, wl = y, None
                        break
            k = i * N + j
            hs[k], bs[k], ws[k], top[k], side[k] = max(1, min(255, h)), biome, max(0, min(255, wl or 0)), surf, sub
    bx = []
    if hasattr(ctx, "k3"):
        _trees3(ctx, lv, x0, z0, size, col, bx)
    _great(ctx, x0, z0, size, bx)
    out = []
    pack(out, bx, x0, z0)
    return b"".join([struct.pack("<4sBBBBiiI", MAGIC_LAND, lv, step, N, 0, x0, z0, len(out)), bytes(hs), bytes(bs), bytes(ws),
                     struct.pack("<%dH" % (N * N), *top), struct.pack("<%dH" % (N * N), *side)] + out)


# ================================================================================================ towns
def _streets(plan, oy=None):
    """The streets as flat strips: [(x, y, z, w, h, d, 0, block)], cells alike and level joined."""
    st, sy, br = plan["streets"], plan.get("sy"), plan.get("bridge") or ()
    kind = {}
    for c, mat in st.items():
        m = mat if isinstance(mat, int) else ROADS.get(mat) or (B.BY_NAME[mat] if mat in B.BY_NAME else ROADS["cobble_road"])
        kind[c] = (m, sy[c] if sy else plan["y"] * 2, c in br)
    out, done = [], set()
    for c in sorted(kind):
        if c in done:
            continue
        k, (x, z) = kind[c], c
        d = 1
        while kind.get((x, z + d)) == k and (x, z + d) not in done and d < 100:
            d += 1
        w = 1
        while w < 100 and all(kind.get((x + w, z + j)) == k and (x + w, z + j) not in done for j in range(d)):
            w += 1
        for i in range(w):
            for j in range(d):
                done.add((x + i, z + j))
        y = k[1] / 2.0 + 1.0                                             # (the top of the paving)
        out.append((x, y - 1.5, z, w, 1.5, d, 0, k[0]))
    return out


def _placed(bp, ox, y, oz, rot, progress=None, order=None):
    """A blueprint's blocks where they stand in the world."""
    w, d, r = bp.w, bp.d, rot
    out = {}
    items = bp.blocks.items()
    if progress is not None and progress < 1.0:
        ys = sorted(k[1] for k in bp.blocks)                  # (half built: as far up as it has got)
        lim = ys[int(max(0.0, progress) * (len(ys) - 1))] if ys else 0
        items = [(k, v) for k, v in items if k[1] <= lim]
    for (x, yy, z), v in items:
        if v[0]:
            a, e = rotate_xz(x, z, w, d, r)
            out[(ox + a, y + yy, oz + e)] = v[0]
    return out


def town(ctx, tid, overrides=None):
    """One town as it is now: '<4sHiiI' (magic, buildings, x, z, boxes) and its boxes."""
    from . import terrain as T1, terrain2 as T2
    ctx.overrides = overrides or {}
    rec = ((ctx.overrides.get(tid) or {}).get("@town") or {}).get("record")
    if rec is not None:
        if tid not in ctx.town_by_id:
            ctx.towns.append(rec)
        ctx.town_by_id[tid] = rec
    t = ctx.town_by_id[tid]
    plan, plots = T1.town_plot_list(ctx, tid)
    out, n = [], 0
    for pl in plots:
        spec = pl.get("spec")
        if not spec or pl.get("demolished") or spec["kind"] in ("field", "graveyard", "garden", "camp"):
            continue
        bp = ctx.blueprint(pl["key"], pl)
        if bp is None:
            continue
        y = pl.get("y")
        y = plan["y"] if y is None else y
        c = _placed(bp, pl["x0"], y, pl["z0"], pl["rot"], pl.get("progress"))
        wb = bp.meta.get("wbox") or (0, 0, 0, bp.w, bp.h, bp.d)
        big, high = max(wb[3] - wb[0], wb[5] - wb[2]), wb[4] - wb[1]
        s = 2 if big <= 26 and high <= 30 else 3 if big <= 40 and high <= 60 else 4
        bx = boxes(c, s, y + 1)
        # (let into the ground a little: seen from afar it is not the ground of the lot)
        pack(out, [(q[0], q[1] - 3, q[2], q[3], q[4] + 3, q[5], q[6], q[7]) if q[1] <= y + s else q for q in bx], t["x"], t["z"])
        n += 1
    pack(out, _streets(plan), t["x"], t["z"])
    lamp = b("lamp_block")
    for f in plan.get("features") or ():
        k, y = f.get("type"), f.get("y", plan["y"])
        if f.get("k") == "street_light" or k in ("lamp", "street_lamp", "lamp_post"):
            pack(out, [(f["x"] + 0.25, y + 3, f["z"] + 0.25, 0.5, 1, 0.5, 0, lamp)], t["x"], t["z"])        # (by night, a point of light)
            continue
        if k in ("street_tree", "tree"):
            wood, leaf = T2.STREET_TREE.get(f.get("tree"), ("oak", "oak"))
            r = 2 if hash64("far", f["x"], f["z"]) % 3 else 1.5
            pack(out, [(f["x"] + 0.5 - r, y + 4, f["z"] + 0.5 - r, r * 2, 3, r * 2, 0, B.LEAVES[leaf]), (f["x"], y, f["z"], 1, 5, 1, 0, B.LOG[wood])], t["x"], t["z"])
        elif k == "set":
            c = {(f["x"] + q[0], y + q[1], f["z"] + q[2]): q[3] for q in f["b"] if q[3] and q[1] > 0}
            if c and max(q[1] for q in c) - y >= 4:
                pack(out, boxes(c, 1 if len(c) < 60 else 2, y + 1), t["x"], t["z"])
    return struct.pack("<4sHiiI", MAGIC_TOWN, n, t["x"], t["z"], len(out)) + b"".join(out)

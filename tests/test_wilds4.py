"""What stands alone in the country of a generation-4 world (sentient/world/wilds4.py, docs/generation4.md).

    python tests/test_wilds4.py [seed]            (about a minute)

Every design of tomb, shrine, tower, ruin and camp is set on real ground for every people that builds it, and somebody walks up to it
from the open country as people do (ai/nav.py): in at the door, down the stair, up the ladder, to every chest there is and to the top of
every tower.  Nothing of it hangs in the air (but what is meant to), no wild tree stands in it, and it is the same whoever makes it.
Then the world as it is made: how many there are, that all sorts occur, and that they keep clear of towns, roads and one another.
"""
import collections
import math
import multiprocessing
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sentient.ai import nav                                                    # noqa: E402
from sentient.world import blocks as B, gen as G, wilds4 as WL                 # noqa: E402
from sentient.world.chunk import H                                             # noqa: E402

FAILS = []
KID = B.KIT_ID


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class Place:
    """The generated chunks round a site, answering what ai/nav.py asks of a world."""

    def __init__(self, ctx, x, z, r):
        self.chunks = {(cx, cz): G.generate(ctx, cx, cz) for cx in range((x - r) >> 4, ((x + r) >> 4) + 1) for cz in range((z - r) >> 4, ((z + r) >> 4) + 1)}
        self.nav_cache = None

    def get(self, x, y, z):
        ch = self.chunks.get((x >> 4, z >> 4))
        return None if ch is None or y < 0 or y >= H else ch.ids[(((x & 15) << 4) | (z & 15)) * H + y]

    def get_meta(self, x, y, z):
        ch = self.chunks.get((x >> 4, z >> 4))
        return ch.meta[(((x & 15) << 4) | (z & 15)) * H + y] if ch is not None and 0 <= y < H else 0


CTX = None


def _start(seed, feats, towns):
    global CTX
    CTX = G.make_context(seed, feats, towns)


HANGS = {"spire", "star_ring", "stepped:elder", "tholos"}      # (what is meant to, or what fell off and is still falling)


def walk_in(job):
    """One design for one people on one piece of ground."""
    kind, name, cult, s, seed = job
    ctx = CTX
    fn = getattr(WL, name)
    key = (s[0] // WL.CELL, s[1] // WL.CELL)
    old = WL.site(ctx, *key)
    try:
        t0 = time.time()
        D = WL.make(ctx, s[0], s[1], s[2], kind, cult, s[5], seed, fn)
        dt = time.time() - t0
        blocks, tiles = D.by_chunk()
        ctx.wild4_sites[key] = s[:3] + (kind, cult, s[5], WL.ROOM[kind] + 6)
        ctx.wild4_made = collections.OrderedDict({key: (blocks, tiles)})
        w = Place(ctx, s[0], s[1], 34)
    except Exception as e:                                                     # noqa: BLE001
        import traceback
        return job, {"error": "%s\n%s" % (e, traceback.format_exc()[-600:])}
    finally:
        ctx.wild4_sites[key] = old
        ctx.__dict__.pop("wild4_made", None)
    out = {"dt": dt, "blocks": len(D.c), "reach": max(max(abs(x - s[0]), abs(z - s[1])) for x, _y, z in D.c)}
    # from the open country before its front - or from another side, where the land itself will not let anybody up there
    been, tried = set(), 0
    for f in ((s[5] + q) & 3 for q in (0, 1, 3, 2)):
        start = None
        for r in (24, 22, 26, 20, 28, 18):
            for side in (0, 3, -3, 6, -6):
                x, z = s[0] + WL.DIRS[f][0] * r + WL.DIRS[(f + 1) & 3][0] * side, s[1] + WL.DIRS[f][1] * r + WL.DIRS[(f + 1) & 3][1] * side
                for y in range(min(H - 4, s[2] + 14), max(4, s[2] - 16), -1):
                    if B.SOLID[w.get(x, y - 1, z) or 0] and nav.node_ok(w, x, y, z):
                        if not B.IS_LEAVES[w.get(x, y - 1, z) or 0]:
                            start = (x, y, z)
                        break
                if start:
                    break
            if start:
                break
        if start is None:
            continue
        tried += 1
        ps = nav.PathSearch(w, start, (start[0], -4000, start[2]), max_nodes=60000, allow_swim=True)
        ps.h = lambda x, y, z: 0.0
        ps.run()
        been = set(ps.came) | {start}
        if any(max(abs(c[0] - s[0]), abs(c[2] - s[1])) <= 3 for c in been):
            break
    if not tried:
        out["error"] = "no open ground about it"
        return job, out
    held, shut = 0, []
    lost = sum(1 for L in tiles.values() for q in L if q[3].get("type") == "chest" and q[3].get("loot") not in (None, "crypt", "wreck", "ancient"))
    for (x, y, z), v in D.c.items():
        if B.CONTAINER[v[0]] and (kind != "ruin" or v[0] != B.bid("crate")):         # (what was smashed on the upper floors of a ruin stays up there)
            held += 1
            if not any(math.dist((x + 0.5, y + 0.5, z + 0.5), (c[0] + 0.5, c[1] + 1.4, c[2] + 0.5)) <= 3.4 for c in been if abs(c[0] - x) <= 3 and abs(c[2] - z) <= 3 and abs(c[1] - y) <= 4):
                shut.append((B.BLOCKS[w.get(x, y, z) or 0]["name"], (x, y, z)))
    out["held"], out["shut"], out["lost"] = held, shut, lost
    out["high"] = max([c[1] for c in been if max(abs(c[0] - s[0]), abs(c[2] - s[1])) <= 6] or [0]) - s[2]
    # anything joined to nothing
    solid = {c for c, v in D.c.items() if v[0] and w.get(*c) == v[0]}
    seen, todo = set(), [c for c in solid if any(w.get(c[0] + dx, c[1] + dy, c[2] + dz) and (c[0] + dx, c[1] + dy, c[2] + dz) not in solid and B.OPAQUE[w.get(c[0] + dx, c[1] + dy, c[2] + dz)]
                                                  for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)) or c[1] <= s[2] - 3]
    seen.update(todo)
    while todo:
        x, y, z = todo.pop()
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    c = (x + dx, y + dy, z + dz)
                    if c in solid and c not in seen:
                        seen.add(c)
                        todo.append(c)
    rest = solid - seen
    out["loose"] = len(rest)
    out["loose_at"] = sorted((B.BLOCKS[D.c[c][0]]["name"], c) for c in rest)[:3]
    # no wild trunk in its clearing that it did not plant itself
    r = WL.ROOM[kind]
    logs = set(B.LOG.values())
    out["trunks"] = sum(1 for x in range(s[0] - r, s[0] + r + 1) for z in range(s[1] - r, s[1] + r + 1) if (x - s[0]) ** 2 + (z - s[1]) ** 2 <= r * r
                        for y in range(max(2, s[2] - 6), min(H, s[2] + 26)) if w.get(x, y, z) in logs and (x, y, z) not in D.c)
    # and the same again, made anew
    E = WL.make(ctx, s[0], s[1], s[2], kind, cult, s[5], seed, fn)
    out["same"] = E.c == D.c and E.tiles == D.tiles
    return job, out


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 31337
    from sentient.world.genesis import create_world
    t0 = time.time()
    wm0, hist, _ = create_world(seed, 2048, version=4)
    towns = list(hist.towns.values()) if isinstance(hist.towns, dict) else list(hist.towns)
    feats = wm0.to_features()
    ctx = G.make_context(seed, feats, towns)
    wm = ctx.wm
    n = wm.size // WL.CELL + 1
    sites = [((gx, gz), WL.site(ctx, gx, gz)) for gx in range(n) for gz in range(n)]
    sites = [q for q in sites if q[1]]
    print("     world of %d blocks, %d towns, %d places alone in the country, in %.0f s" % (wm.size, len(towns), len(sites), time.time() - t0), flush=True)
    kinds = collections.Counter(s[3] for _k, s in sites)
    peoples = collections.Counter(s[4] for _k, s in sites)
    check(len(sites) >= (wm.size / 2048.0) ** 2 * 45 and all(kinds[k] >= 2 for k, _w in WL.KINDS), "there is something to find out there, of every sort: %s" % dict(kinds))
    check(len(peoples) >= 4, "of many peoples: %s" % dict(peoples))
    clash = [(s, t["name"]) for _k, s in sites for t in towns if math.hypot(s[0] - t["x"], s[1] - t["z"]) < t["r"] * 1.2 + s[6]]
    check(not clash, "none of them stands in a town (%d do)" % len(clash))
    on_road = [s[:4] for _k, s in sites if any((wm.column(s[0] + dx, s[1] + dz)[2] or {}).get("road") is not None for dx in range(-8, 9, 2) for dz in range(-8, 9, 2))]
    check(not on_road, "or on a road (%d do)" % len(on_road))
    close = [(a[:4], b_[:4]) for i, (_k, a) in enumerate(sites) for (_q, b_) in sites[i + 1:] if math.hypot(a[0] - b_[0], a[1] - b_[1]) < a[6] + b_[6] - 4]
    check(len(close) <= len(sites) // 20, "they keep out of one another's way (%d pairs close together)" % len(close))
    # every design, for every people that has it
    jobs, k = [], 0
    pool = [s for _k, s in sites]
    for kind, table in (("tomb", WL.TOMBS), ("shrine", WL.SHRINES), ("tower", WL.TOWERS)):
        for cult, fns in table.items():
            for fn in sorted({f.__name__ for f in fns}):
                jobs.append((kind, fn, cult))
    for cult in WL.STUFF:
        jobs.append(("ruin", "ruin", cult))
    jobs += [("ruin", "hamlet", c) for c in ("hearth", "frost", "sun", "neo")] + [("camp", "camp", c) for c in ("ashen", "sun", "frost")]
    todo = []
    for kind, fn, cult in jobs:
        k += 1
        good = [s for s in pool if s[3] == kind] or pool
        same = [s for s in good if s[4] == cult] or good
        todo.append((kind, fn, cult, same[k * 7 % len(same)], 1000 + k * 17))
    bad = collections.defaultdict(list)
    slow, held, reach = [], 0, 0
    with multiprocessing.get_context("spawn").Pool(min(4, max(2, multiprocessing.cpu_count())), _start, (seed, feats, towns)) as p:
        for (kind, fn, cult, s, _sd), o in p.imap_unordered(walk_in, todo):
            nm = "%s:%s" % (fn, cult)
            if o.get("error"):
                bad["error"].append((nm, o["error"]))
                continue
            held += o["held"]
            reach = max(reach, o["reach"])
            if o["shut"]:
                bad["shut"].append((nm, s[:3], o["shut"][:3]))
            if o["lost"]:
                bad["shut"].append((nm, "a chest nobody knows how to stock"))
            if not o["held"]:
                bad["empty"].append(nm)
            if kind == "tower" and o["high"] < 8:
                bad["low"].append((nm, s[:3], o["high"]))
            if o["loose"] and fn not in HANGS and nm not in HANGS:
                bad["loose"].append((nm, s[:3], o["loose"], o["loose_at"]))
            if o["trunks"]:
                bad["trunks"].append((nm, s[:3], o["trunks"]))
            if not o["same"]:
                bad["differ"].append(nm)
            slow.append((round(o["dt"], 2), nm))
    check(not bad["error"], "all %d of them stand on real ground %s" % (len(todo), bad["error"][:2]))
    check(not bad["shut"], "one can walk in from the open country to everything that is kept in them (%d chests; shut off: %s)" % (held, bad["shut"][:6]))
    check(not bad["empty"], "in every one there is something to find %s" % bad["empty"][:5])
    check(not bad["low"], "one can climb every tower %s" % bad["low"][:6])
    check(not bad["loose"], "nothing hangs in the air that is not meant to %s" % bad["loose"][:5])
    check(not bad["trunks"], "no wild tree stands in them %s" % bad["trunks"][:5])
    check(not bad["differ"], "whoever makes one makes the same %s" % bad["differ"][:5])
    check(reach <= WL.REACH, "none reaches further than it says (%d of %d blocks)" % (reach, WL.REACH))
    slow.sort(reverse=True)
    check(slow[0][0] < 6.0, "none takes long to make (%s)" % slow[:3])
    # the horizon has them too
    from sentient.world import farview as FV
    (_k, s) = next(q for q in sites if q[1][3] == "tower")
    L = []
    FV._great(ctx, s[0] // 128 * 128, s[1] // 128 * 128, 128, L)
    check(len(L) >= 1, "and one sees a tower from far off (%d boxes in the distance)" % len(L))
    print("---- %s in %.0f s" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0), flush=True)
    sys.stdout.flush()
    os._exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()

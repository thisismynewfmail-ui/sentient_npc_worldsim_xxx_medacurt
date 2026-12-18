"""Build a v2 prototype plan and prove it with nav's own moves, walkcheck, the lining rule and light (scratch)."""
import collections
import sys
import time

sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/plan/proto_amended")
import gen2           # noqa: E402
import walk           # noqa: E402
import render         # noqa: E402
from grid import B, UNDEF, AIR   # noqa: E402
from sentient.ai import nav      # noqa: E402

FAILS = collections.Counter()
EX = {}


def fail(k, what):
    FAILS[k] += 1
    EX.setdefault(k, what)


def build(seed=1234, doctrine="harvest", size="large", decks=(1, 2, 3)):
    import deck1
    h = gen2.Hive2(seed, doctrine, size)
    h.surface_floor()
    h.ramp2()
    h.keepers_stair()
    h.surface_lock_shaft()
    h.column()
    deck1.build(h)
    if 2 in decks:
        import deck2
        deck2.build(h)
    if 3 in decks:
        import deck3
        deck3.build(h)
    gen2.surface(h)
    import spots
    spots.place(h)
    h.sealed = gen2.seal(h)
    if hasattr(gen2, "lights"):
        gen2.lights(h)
    for d in h.devices:
        d.setdefault("deck", "surface" if d["a"][1] >= 0 else "d1")
        d.setdefault("ch", gen2.GLYPH.get(d["kind"], "?"))
    return h


def plan_of(h):
    return {"grid": h.g, "columns": h.columns(), "y_max": 20, "devices": h.devices}


def lining(h):
    g = h.g
    n = 0
    bad = 0
    for x in range(g.x0 + 1, g.x0 + g.nx - 1):
        for z in range(g.z0 + 1, g.z0 + g.nz - 1):
            for y in range(g.y0 + 1, 1):
                v = g.get(x, y, z)
                if v is None:
                    continue
                if v and B.OPAQUE[v] and B.SHAPE[v] == "cube":
                    continue
                n += 1
                for q in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                    if not g.defined(*q):
                        # the core/skirt column rule defines local -7..-1 (core) and the surface
                        c = h_cols.get((q[0], q[2]))
                        if c is not None:
                            fill_to, clear_from, top = c
                            if fill_to - 6 <= q[1] <= fill_to or clear_from <= q[1] <= 20:
                                continue
                        bad += 1
                        fail("lining: an open cell next to the land's own", (x, y, z, "->", q))
                        break
    return n, bad


h_cols = {}


def targets(h):
    out = []
    for d in h.devices:
        out.append(("%s stand" % d["kind"], tuple(d["stand"])))
        if d["kind"] in gen2.WALK_IN2 and SHAPE_OK(d):
            out.append(("%s anchor" % d["kind"], tuple(d["a"])))
        for c in d.get("walk", ()):
            out.append(("%s walk" % d["kind"], tuple(c)))
    for p in h.pens:
        out.append(("pen outside", tuple(p["outside"])))
        out.append(("pen inside", tuple(p["inside"])))
    for a in h.anchors:
        if a["k"] in ("vault", "gullet", "gate", "pad"):
            out.append((a["k"], tuple(a["s"])))
    for p in h.portals:
        out.append(("portal %s top" % p["id"], tuple(p["top"])))
        out.append(("portal %s bottom" % p["id"], tuple(p["bottom"])))
    return out


def SHAPE_OK(d):
    return gen2.KIND_SHAPE.get(d["kind"]) == "carpet"


def walks(h, verbose=True):
    plan = plan_of(h)
    w = walk.World(plan)
    g = h.g
    boxx = (g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)
    start = (29, 1, -1)
    t0 = time.time()
    edges = {}
    R = walk.nav_reach(w, start, boxx, keys=True, edges=edges)
    t_nav = time.time() - t0
    back = walk.back_reach(edges, start)
    tg = targets(h)
    for what, c in tg:
        if not nav.node_ok(w, *c):
            fail("%s: not a standing cell (nav)" % what, c)
            continue
        if c not in R:
            fail("%s: unreachable (nav)" % what, c)
        elif c not in back:
            fail("%s: no way back (nav)" % what, c)
    trapped = [c for c in R if c not in back]
    if trapped:
        fail("trapped cells (nav)", "%d e.g. %s" % (len(trapped), trapped[:4]))
    hops = [c for c, (s, how) in R.items() if how == "hop"]
    if hops:
        fail("hops", "%d e.g. %s" % (len(hops), hops[:4]))
    floors = {1, -14, -25, -36}
    off = collections.Counter()
    offex = {}
    for c, (s, how) in R.items():
        if c[1] in floors:
            continue
        below = w.get(c[0], c[1] - 1, c[2])
        if below and (B.SHAPE[below] == "stairs" or below in (B.HOLLOW_GRATE, B.HOLLOW_DECK)):
            continue
        off[c[1]] += 1
        offex.setdefault(c[1], c)
    if off:
        fail("reachable off a floor, stair, catwalk", dict(off), ) if False else fail("off-floor", "%s e.g. %s" % (dict(off), offex))
    t0 = time.time()
    Rw, st = walk.wc_reach(w, start, boxx, -40, 21)
    t_wc = time.time() - t0
    for what, c in tg:
        if st(*c) and c not in Rw:
            fail("%s: unreachable (walkcheck)" % what, c)
    only_nav = [c for c in R if c not in Rw and w.get(*c) != B.DISPLAY_STAND]
    only_wc = [c for c in Rw if c not in R and nav.node_ok(w, *c)]
    if only_nav:
        fail("nav-only cells", "%d e.g. %s" % (len(only_nav), sorted(only_nav)[:6]))
    if only_wc:
        fail("walkcheck-only cells", "%d e.g. %s" % (len(only_wc), sorted(only_wc)[:6]))
    R0 = walk.nav_reach(w, start, boxx, keys=False)
    inner = [c for c in R0 if 2 <= c[0] <= 57 and 2 <= c[2] <= 57]
    if inner:
        fail("enterable without the key", inner[:3])
    by = collections.Counter(c[1] for c in R)
    if verbose:
        print("nav %d cells (%.1f s), walkcheck %d (%.1f s); by y: %s" % (len(R), t_nav, len(Rw), t_wc, sorted(by.items())))
    return R, w


def report():
    if FAILS:
        for k, n in sorted(FAILS.items()):
            print("FAIL %-60s x%d  e.g. %s" % (k, n, EX[k]))
    else:
        print("all checks passed")


if __name__ == "__main__":
    size = sys.argv[1] if len(sys.argv) > 1 else "large"
    decks = tuple(int(c) for c in (sys.argv[2] if len(sys.argv) > 2 else "1"))
    t0 = time.time()
    h = build(1234, "harvest", size, decks)
    print("build %.2f s, defined cells %d, devices %d" % (time.time() - t0, h.g.count_defined(), len(h.devices)))
    h_cols.update(h.columns())
    n, bad = lining(h)
    print("lining: %d open cells below the surface, %d bad" % (n, bad))
    R, w = walks(h)
    t0 = time.time()
    a0 = gen2.light_cover_bfs(h, R)
    t_bfs = time.time() - t0
    print("light: the generator's BFS pass added %d nodes (%.2f s)" % (a0, t_bfs))
    w = walk.World(plan_of(h))
    t0 = time.time()
    added, dark = gen2.light_cover(h, R, w, passes=0)
    print("light: %d nodes added by the coverage pass, %d reachable cells still under 5 (%.1f s)" % (added, dark, time.time() - t0))
    if dark:
        fail("dark cells", dark)
    report()
    plan = plan_of(h)
    lo = int(gen2.AX[0] - gen2.HALF[size][2]) - 1
    hi = int(gen2.AX[0] + gen2.HALF[size][2]) + 1
    for feet in [1, -14, -25, -36][: 1 + max(decks)]:
        print("=== feet", feet)
        for ln in render.deck_plan(plan, w, feet, lo, hi, lo, hi, upper=7, reach=R):
            print(ln)

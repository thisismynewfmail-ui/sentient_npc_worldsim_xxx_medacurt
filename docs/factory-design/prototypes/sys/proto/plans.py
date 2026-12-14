import sys
sys.path.insert(0, ".")
import check, walk, render, gen2
from grid import B, AIR
from sentient.ai import nav

def plan_lines(h, feet, x0, x1, z0, z1, R):
    plan = check.plan_of(h)
    w = walk.World(plan)
    lines = render.deck_plan(plan, w, feet, x0, x1, z0, z1, upper=7, reach=R)
    out = []
    for ln in lines:
        out.append(ln.replace("*", ".").rstrip())
    return out

for size in sys.argv[1:]:
    h = check.build(1234, "harvest", size)
    R, w = check.walks(h, verbose=False)
    gen2.light_cover_bfs(h, R)
    g = h.g
    bands = {"d1": (-14, -4), "d2": (-25, -16), "d3": (-36, -27)}
    with open("/tmp/claude-0/s/700943689241/scratchpad/factory/sys/plans_%s.txt" % size, "w") as f:
        for dk, feet in (("d1", -14), ("d2", -25), ("d3", -36)):
            lo, hi = bands[dk]
            xs, zs = [], []
            for x in range(g.x0, g.x0 + g.nx):
                for z in range(g.z0, g.z0 + g.nz):
                    for y in range(feet, hi + 1):
                        if g.get(x, y, z) == AIR:
                            xs.append(x); zs.append(z); break
            x0, x1, z0, z1 = min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1
            f.write("=== %s %s (feet %d): x %d..%d (columns), z %d..%d (rows)\n" % (size, dk, feet, x0, x1, z0, z1))
            # a ruler every 10
            ruler = "".join(("|" if x % 10 == 0 else " ") for x in range(x0, x1 + 1))
            f.write("     " + ruler + "\n")
            for z, ln in zip(range(z0, z1 + 1), plan_lines(h, feet, x0, x1, z0, z1, R)):
                f.write("%4d %s\n" % (z, ln))
            f.write("\n")
            # the deck's upper walking levels (tiers, balconies, the mezzanine, catwalks), cropped to what is walked there
            import collections
            by = collections.Counter(c[1] for c in R if feet < c[1] <= hi)
            for yl in sorted((y for y, n in by.items() if n >= 40), reverse=True):
                cs = [c for c in R if c[1] == yl]
                ux0, ux1 = min(c[0] for c in cs) - 2, max(c[0] for c in cs) + 2
                uz0, uz1 = min(c[2] for c in cs) - 2, max(c[2] for c in cs) + 2
                f.write("=== %s %s upper level (feet %d, %d walked cells): x %d..%d, z %d..%d\n" % (
                    size, dk, yl, len(cs), ux0, ux1, uz0, uz1))
                ruler = "".join(("|" if x % 10 == 0 else " ") for x in range(ux0, ux1 + 1))
                f.write("     " + ruler + "\n")
                for z, ln in zip(range(uz0, uz1 + 1), plan_lines(h, yl, ux0, ux1, uz0, uz1, R)):
                    f.write("%4d %s\n" % (z, ln))
                f.write("\n")
    print(size, "written")

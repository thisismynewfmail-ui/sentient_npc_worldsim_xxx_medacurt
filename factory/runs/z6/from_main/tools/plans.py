"""plans.py <root> <out dir> <variants> <sizes> [doctrine]: for every variant and size: ASCII plans (tools/hive_plans.deck_lines, every device in)
into <out>/v<NN>_<size>.txt and one PNG sheet per variant and deck with all the sizes side by side."""
import collections, os, sys, time
os.environ["Z6_ROOT"] = sys.argv[1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vtool as V
sys.path.insert(0, os.path.join(sys.argv[1], "tools"))
import hive_plans as HP
from sentient.hollow.hive2 import walk as W
out, sizes = sys.argv[2], sys.argv[4].split(",")
vs = range(len(V.VR.TABLE)) if sys.argv[3] == "all" else [int(q) for q in sys.argv[3].split(",")]
doc = sys.argv[5] if len(sys.argv) > 5 else "harvest"
px = int(os.environ.get("PX", "5"))
os.makedirs(out, exist_ok=True)
def ascii_plan(plan, v, size):
    G2 = V.G2
    cells = G2.overlay(plan, present=lambda s: not s["id"].startswith("grow:"), standins=True)
    g = plan["grid"]
    world = W.World(g, plan["columns"], plan["y_max"], overlay=cells)
    R = W.nav_reach(world, tuple(plan["gate"]["outside"]), W.in_box((g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)))
    L = ["# variant %d %s/%s %s %s: %d devices, %d walked cells, extent %s, forms %s" % (v, V.VR.TABLE[v].d2, V.VR.TABLE[v].d3, size, doc,
         len(plan["devices"]), len(R), plan["extent"], V.VR.TABLE[v].forms)]
    for dk in plan["decks"]:
        feet, hi = dk["feet"], dk["top"]
        xs, zs = [], []
        for x in range(g.x0, g.x0 + g.nx):
            for z in range(g.z0, g.z0 + g.nz):
                if any(g.get(x, y, z) == V.AIR for y in range(feet, hi + 1)):
                    xs.append(x); zs.append(z)
        x0, x1, z0, z1 = min(xs) - 1, max(xs) + 1, min(zs) - 1, max(zs) + 1
        L.append("=== deck %d %s: x %d..%d, z %d..%d" % (dk["id"], dk["name"], x0, x1, z0, z1))
        L.append("     " + "".join(("|" if x % 10 == 0 else " ") for x in range(x0, x1 + 1)))
        for z, ln in zip(range(z0, z1 + 1), HP.deck_lines(plan, world, R, feet, x0, x1, z0, z1, cells)):
            L.append("%4d %s" % (z, ln))
    return "\n".join(L) + "\n"
for v in vs:
    items = []
    for size in sizes:
        t = time.time()
        try:
            h, plan, spans = V.build(v, size, doc)
        except Exception as e:
            print("ERR", v, size, type(e).__name__, str(e)[:300]); continue
        items.append(("v%d %s/%s %s" % (v, V.VR.TABLE[v].d2, V.VR.TABLE[v].d3, size), h, plan))
        open(os.path.join(out, "v%02d_%s.txt" % (v, size)), "w").write(ascii_plan(plan, v, size))
        print("v%d %s %.1f s" % (v, size, time.time() - t)); sys.stdout.flush()
    for dk in (1, 2, 3):
        if items:
            V.sheet(items, os.path.join(out, "v%02d_d%d.png" % (v, dk)), deck=dk, px=px)
print("plans done")

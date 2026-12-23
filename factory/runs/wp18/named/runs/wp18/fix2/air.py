"""How much air stands over each memory loom of real blueprints, and round it: the lowest solid block over its anchor cell, over a
3 x 3 of cells round it (v1 and v2 generators). air.py <root>"""
import os, sys, collections
ROOT = os.path.abspath(sys.argv[1]); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); os.chdir(ROOT)
from sentient.hollow import hive_gen as G1, hive_gen2 as G2
def report(tag, bp):
    b = bp.get("blocks")
    C = collections.Counter()
    ex = None
    for s in bp["devices"]:
        if s["kind"] != "memory": continue
        a = s["a"]
        def up(x, z):
            for h in range(1, 9):
                v = get(b, (x, a[1] + h, z))
                if v not in (None, 0, "air", "hollow_air"): return h, v
            return 9, None
        r = [up(a[0] + dx, a[2] + dz)[0] for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
        C[(up(a[0], a[2])[0], min(r))] += 1
        ex = ex or [up(a[0] + dx, a[2] + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
    print(tag, "looms by (solid block over the anchor at +n, lowest over the 3 x 3):", dict(C), "one:", ex)
def get(b, p):
    if isinstance(b, dict):
        v = b.get(p)
        return v[0] if isinstance(v, (tuple, list)) else v
    raise SystemExit(type(b))
for size in ("small", "medium"):
    report("v1 " + size, G1.build_hive(4242, "labor", size))
for seed in (7, 11):
    report("v2 small %d" % seed, G2.build_hive2(seed, "harvest", "small"))

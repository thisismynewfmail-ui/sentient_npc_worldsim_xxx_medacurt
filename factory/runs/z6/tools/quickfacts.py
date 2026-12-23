"""quickfacts.py <root> <variants|all> <sizes> <doctrines>: test_hive_gen2.check_variant on every plan without the walks (the walked
distances and the Long Throat's width are left out): rooms, hall sizes, placements, mains, tanks, doors, stations, belts, decks
parted, sightlines, half extents."""
import os, sys, time
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, root)
import test_hive_gen2 as T2
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import variants as VR
assert G2.__file__.startswith(root), G2.__file__
T2.hall_steps = lambda p, i: {}
T2.HW.nav_reach = lambda *a, **k: {}
T2.throat_width = lambda p, R, d: (9.0, 0)
vs = range(1, len(VR.TABLE)) if sys.argv[2] == "all" else [int(q) for q in sys.argv[2].split(",")]
t0 = time.process_time()
bad = n = 0
for size in sys.argv[3].split(","):
    for doc in sys.argv[4].split(","):
        for v in vs:
            T2.FAILS.clear(); T2.EXAMPLES.clear()
            tag = "%d %s/%s" % (v, size, doc)
            try:
                p = G2.build_hive2(1234, doc, size, strict=True, variant=v)
                T2.check_header(p, tag, 1234, doc, size)
                T2.check_extent(p, tag)
                cf = T2.configs(p)
                T2.check_static(p, tag, cf[0][2], cf[0][3])
                T2.check_logistics(p, tag, cf[0][2])
                T2.check_variant(p, v, tag, {"R": {}}, cf[1][2])
            except Exception as e:
                import traceback; traceback.print_exc()
                T2.fail("exception", "%s %r" % (tag, e))
            n += 1
            if T2.FAILS:
                bad += 1
                for k, c in T2.FAILS.items():
                    print("BAD %s x%d %s: %s" % (tag, c, k, str(T2.EXAMPLES[k])[:300])); sys.stdout.flush()
        print("%s/%s done, %.0f s" % (size, doc, time.process_time() - t0)); sys.stdout.flush()
print("%d plans, %d bad" % (n, bad))

"""vt.py <root> <v,v,...|all> <sizes> <doctrines>: run_variant of a tree's test for some variants, printed as they come."""
import os, sys, time, traceback
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, root)
sys.argv = [sys.argv[0]] + sys.argv[2:]
import test_hive_gen2 as TT
assert TT.G2.__file__.startswith(root), TT.G2.__file__
vs = range(1, len(TT.VR.TABLE)) if sys.argv[1] == "all" else [int(x) for x in sys.argv[1].split(",")]
sizes, docs = sys.argv[2].split(","), sys.argv[3].split(",")
bad = 0
for size in sizes:
    for v in vs:
        for doc in docs:
            t = time.process_time()
            try:
                f, ex, row = TT.run_variant(v, size, doc)
            except Exception:
                traceback.print_exc(); bad += 1; continue
            print("ok  " if not f else "FAIL", v, TT.VR.TABLE[v].d2, TT.VR.TABLE[v].d3, size, doc, "%.1f s" % (time.process_time() - t), row[4:])
            for k in sorted(f):
                print("    ", f[k], k, "::", str(ex[k])[:420])
            bad += bool(f)
            sys.stdout.flush()
print("variants done, %d bad" % bad)

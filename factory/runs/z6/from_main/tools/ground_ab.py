"""ground_ab.py <root> <variants> <seeds> <doctrine/size,...> [days]: tests/test_hollow_ground.py's own days() on the same seed with one layout variant or
another: the lowest bank from the second day on, the looks with somebody at the wheel / at the looms, the last look."""
import os, sys, time
root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, root)
import test_hollow_ground as TG
from sentient.hollow import hive_gen2 as G2
assert G2.__file__.startswith(root), G2.__file__
vs = [int(v) for v in sys.argv[2].split(",")]
seeds = [int(v) for v in sys.argv[3].split(",")]
what = [q.split("/") for q in sys.argv[4].split(",")]
days = float(sys.argv[5]) if len(sys.argv) > 5 else 4.0
for doctrine, size in what:
    for seed in seeds:
        for v in vs:
            G2.variant_of = lambda s, v=v: v
            t0 = time.time()
            H, hive, rows = TG.alone(doctrine, size, seed=seed, days=days)
            late = [r for r in rows if r[0] >= 24]
            low = min(min(r[2]) for r in late)
            print("%s/%s seed %d variant %2d: lowest bank %.2f  wheel %2d looms %2d of %d looks  end %s  (%.0f s)" % (
                doctrine, size, seed, v, low, sum(1 for r in late if r[1].get("dynamo")), sum(1 for r in late if r[1].get("loom")),
                len(late), rows[-1][2], time.time() - t0)); sys.stdout.flush()

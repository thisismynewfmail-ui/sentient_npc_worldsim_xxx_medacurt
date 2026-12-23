"""Stand cells of every holding kind of real blueprints in the device's own frame: {kind: {"v1": [x, y, z], "v2": [...]}}"""
import json, os, sys, collections, math
ROOT = os.path.abspath(sys.argv[1]); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); os.chdir(ROOT)
from sentient.hollow import devices as D, hive_gen as G1, hive_gen2 as G2
D.load_kinds()
def loc(f, dx, dz):
    y = -f * math.pi / 2; c, s = math.cos(y), math.sin(y)
    return round(c * dx - s * dz), round(s * dx + c * dz)
C = collections.defaultdict(collections.Counter)
for size in ("small", "medium"):
    for tag, bp in (("v1", G1.build_hive(4242, "labor", size)), ("v2", G2.build_hive2(7, "harvest", size, blocks=False))):
        for s in bp["devices"]:
            if s.get("stand"):
                a, st = s["a"], s["stand"]; lx, lz = loc(s["f"], st[0] - a[0], st[2] - a[2])
                C[(s["kind"], tag)][(lx, st[1] - a[1], lz)] += 1
out = {}
for (k, tag), c in sorted(C.items()):
    out.setdefault(k, {})[tag] = [list(p) for p, _ in c.most_common(3)]
json.dump({"stands": out}, open(sys.argv[2], "w"))
print(json.dumps(out))

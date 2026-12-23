"""Every Ganglion bay of every size (and three seeds), in the device's own frame: which of its four sides are solid at y 0..2,
the ceiling's height over the anchor, and where the stand cell is.  One line a distinct result, with how often it came."""
import collections, os, sys
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G
from sentient.hollow.hive2 import grid as GR
from sentient.world import blocks as B
AIR = getattr(GR, "AIR", 0)
seen = collections.OrderedDict()
n = 0
for size, docs, seeds in (("small", ("choir", "harvest"), (7, 11)), ("medium", ("choir", "labor"), (7,)), ("large", ("choir",), (7, 11))):
    for doc in docs:
        for seed in seeds:
            h = G.build(seed, doc, size)
            n += 1
            for d in h.devices:
                if d["kind"] != "ganglion":
                    continue
                ax, ay, az = d["a"]; f = d["f"]
                fx, fz = B.DIRS[f]; rx, rz = B.DIRS[(f + 1) & 3]
                def solid(lx, y, lz):
                    return h.g.get(ax + rx * lx - fx * lz, ay + y, az + rz * lx - fz * lz) != AIR
                side = lambda lx, lz: "".join("#" if solid(lx, y, lz) else "." for y in range(3))
                top = next((y for y in range(1, 9) if solid(0, y, 0)), 9)
                sx, sy, sz = d["stand"]
                wx, wz = sx - ax, sz - az
                key = (size, d.get("var"), d["deck"], d.get("hall") or d.get("room"),
                       "right(+x)=%s left(-x)=%s back(+z)=%s front(-z)=%s ceiling y=%d stand local=(%d,%d)" % (
                           side(1, 0), side(-1, 0), side(0, 1), side(0, -1), top, rx * wx + rz * wz, -(fx * wx + fz * wz)))
                seen[key] = seen.get(key, 0) + 1
print("hives built:", n)
for k, c in seen.items():
    print("%-6s %-5s deck %d %-11s x%d  %s" % (k[0], k[1], k[2], k[3], c, k[4]))

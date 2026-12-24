import sys
sys.path.insert(0, ".")
import check
from grid import AIR
h = check.build(1234, sys.argv[2] if len(sys.argv) > 2 else "harvest", sys.argv[1] if len(sys.argv) > 1 else "large", (1, 2, 3))
g = h.g
bands = {"d1": (-14, -4), "d2": (-25, -16), "d3": (-36, -27)}
for dk, (lo, hi) in bands.items():
    xs, zs = [], []
    for x in range(g.x0, g.x0 + g.nx):
        for z in range(g.z0, g.z0 + g.nz):
            for y in (lo, lo + 1):
                if g.get(x, y, z) == AIR:
                    xs.append(x); zs.append(z); break
    print(dk, "x", min(xs), max(xs), "z", min(zs), max(zs), "across", max(xs) - min(xs) + 1, max(zs) - min(zs) + 1,
          "max |off| from 30:", max(max(abs(x - 29.5) for x in xs), max(abs(z - 29.5) for z in zs)))

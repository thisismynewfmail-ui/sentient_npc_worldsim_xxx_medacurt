import sys
sys.path.insert(0, ".")
import check, walk, gen2
from sentient.ai import nav
from grid import B
h = check.build(1234, "harvest", "large", (1,))
plan = check.plan_of(h)
w = walk.World(plan)
def show(c):
    v = w.get(*c); print(c, B.block_name(v) if v else "air", "node_ok", nav.node_ok(w, *c))
for c in [(-1,-11,14),(-1,-11,1),(4,-11,1),(4,-12,2),(4,-13,3),(4,-14,5),(4,-11,2),(-1,-11,24),(0,-11,25),(4,-11,26),(8,-11,14)]:
    show(c)
# column at x=4, z=2..5
for z in range(0, 7):
    print(z, [ (y, B.block_name(w.get(4,y,z)) if w.get(4,y,z) else '.') for y in range(-15, -7)])
g = h.g
boxx = (g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)
R = walk.nav_reach(w, (29, 1, -1), boxx, keys=True)
for c in [(4,-14,6),(4,-14,5),(4,-13,4),(4,-12,3),(4,-11,2),(4,-11,1),(-1,-11,1),(8,-11,1),(8,-11,5),(-1,-11,6)]:
    print(c, c in R)
print("nz", [c for c in R if c[1] == -11][:40])

import sys
sys.path.insert(0, ".")
import check, gen2, walk
from grid import B
h = check.build(1234, "harvest", "large")
R, w = check.walks(h, verbose=False)
gen2.light_cover_bfs(h, R)
w = walk.World(check.plan_of(h))
g = h.g
lit = walk.light_map(w, (g.x0, g.y0, g.z0), (g.x0 + g.nx - 1, 0, g.z0 + g.nz - 1))
dark = [c for c in R if c[1] < 0 and lit.get(c, 0) < 5]
print(dark, [lit.get(c, 0) for c in dark])
for c in dark:
    x, y, z = c
    for yy in range(y - 2, y + 3):
        print(yy, [B.block_name(w.get(x + dx, yy, z)) if w.get(x + dx, yy, z) else '.' for dx in (-2, -1, 0, 1, 2)])

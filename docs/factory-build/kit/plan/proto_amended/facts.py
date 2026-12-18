import sys, collections, time
sys.path.insert(0, ".")
import check, table
from grid import AIR, UNDEF
for size in ("small", "medium", "large"):
    a = check.build(1234, "harvest", size); b = check.build(1234, "harvest", size)
    same = a.g.ids == b.g.ids and a.g.meta == b.g.meta and [d["id"] for d in a.devices] == [d["id"] for d in b.devices]
    g = a.g
    bands = {"d1": (-14, -4), "d2": (-25, -16), "d3": (-36, -27)}
    ext = {}
    allx, allz = [], []
    for dk, (lo, hi) in bands.items():
        xs, zs = [], []
        for x in range(g.x0, g.x0 + g.nx):
            for z in range(g.z0, g.z0 + g.nz):
                for y in (lo, lo + 1):
                    if g.get(x, y, z) == AIR:
                        xs.append(x); zs.append(z); break
        ext[dk] = (min(xs), min(zs), max(xs), max(zs))
        allx += xs; allz += zs
    # the extent of every defined underground cell (linings included)
    dx, dz = [], []
    for x in range(g.x0, g.x0 + g.nx):
        for z in range(g.z0, g.z0 + g.nz):
            for y in range(-40, 0):
                if g.get(x, y, z) is not None:
                    dx.append(x); dz.append(z); break
    devs = collections.Counter(d["deck"] for d in a.devices)
    slots = sum(d["slots"] for d in a.devices if d["kind"] not in ("rest", "nexus", "vine", "skinvat", "stand", "pen", "tally", "censer", "carillon", "maw"))
    print(size, "deterministic" if same else "DIFFERENT", "| interior per deck", ext, "| all defined x %d..%d z %d..%d (%d x %d)" % (
        min(dx), max(dx), min(dz), max(dz), max(dx) - min(dx) + 1, max(dz) - min(dz) + 1), "| devices", dict(devs), "| holding slots", slots,
        "| defined cells", g.count_defined())

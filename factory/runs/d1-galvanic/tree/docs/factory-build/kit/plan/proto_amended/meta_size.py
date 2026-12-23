"""Size of the plan meta the worker hands back (devices, rooms, portals with their cells, cover map) - scratch."""
import sys, pickle, time, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check, walk
h = check.build(1234, "harvest", "large")
plan = check.plan_of(h)
w = walk.World(plan)
g = h.g
edges = {}
R = walk.nav_reach(w, (29, 1, -1), (g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2), keys=True, edges=edges)
# portal cells: every move between two different rooms' boxes (a fair upper bound of what `portals` carries)
def room_of(c):
    for k, v in h.rooms.items():
        b = v["box"]
        if b[0] <= c[0] <= b[3] and b[1] - 1 <= c[1] <= b[4] and b[2] <= c[2] <= b[5]:
            return k
    return None
rm = {c: room_of(c) for c in R if c[1] < 1}
por = collections.defaultdict(list)
for b_, srcs in edges.items():
    for a_ in srcs:
        ra, rb = rm.get(a_), rm.get(b_)
        if ra != rb and ra and rb:
            por[(ra, rb)].append(list(b_))
cover = {}
for x in range(g.x0, g.x0 + g.nx):
    for z in range(g.z0, g.z0 + g.nz):
        if -6 <= x <= 65 and -6 <= z <= 65:
            continue
        for y in range(-1, g.y0 - 1, -1):
            if g.defined(x, y, z):
                cover[(x, z)] = y
                break
meta = {"devices": h.devices, "rooms": h.rooms, "pens": h.pens, "anchors": h.anchors, "vaults": h.vaults,
        "gullets": h.gullets, "portals": [{"a": k[0], "b": k[1], "cells": v} for k, v in por.items()],
        "cover": cover}
t0 = time.time()
blob = pickle.dumps(meta, protocol=pickle.HIGHEST_PROTOCOL)
t1 = time.time()
pickle.loads(blob)
t2 = time.time()
print("meta pickled %d KB (dump %.1f ms, load %.1f ms); devices %d, rooms %d, portal pairs %d (%d cells), cover columns %d"
      % (len(blob) // 1024, (t1 - t0) * 1000, (t2 - t1) * 1000, len(h.devices), len(h.rooms), len(por),
         sum(len(v) for v in por.values()), len(cover)))

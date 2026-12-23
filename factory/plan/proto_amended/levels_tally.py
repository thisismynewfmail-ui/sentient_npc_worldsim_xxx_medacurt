"""Rooms' walking levels (scratch): which reachable underground cells are outside every named room, and which rooms have
cells above their floor (catwalks, tiers, mezzanines) - the data the plan's `levels` must declare."""
import sys, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check
from grid import B
size = sys.argv[1] if len(sys.argv) > 1 else "large"
h = check.build(1234, "harvest", size)
R, w = check.walks(h, verbose=False)
rooms = h.rooms
vol = {k: (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1) for k, v in rooms.items() for b in [v["box"]]}
order = sorted(rooms, key=lambda k: vol[k])


def room_of(c):
    x, y, z = c
    for k in order:
        b = rooms[k]["box"]
        if b[0] <= x <= b[3] and b[1] - 1 <= y <= b[4] and b[2] <= z <= b[5]:
            return k
    return None


outside = collections.Counter()
outex = {}
lev = collections.defaultdict(collections.Counter)
n = 0
for c in R:
    if c[1] >= 1:
        continue
    n += 1
    below = w.get(c[0], c[1] - 1, c[2])
    stairs = below and B.SHAPE[below] == "stairs"
    r = room_of(c)
    if r is None:
        key = "stairs" if stairs else "floor %d" % c[1]
        outside[key] += 1
        outex.setdefault(key, c)
        continue
    if stairs:
        continue
    lev[r][c[1] - rooms[r]["box"][1]] += 1
print(size, "underground reachable", n, "; outside every named room:", sum(outside.values()))
for k, v in outside.most_common(12):
    print("   ", k, v, "e.g.", outex[k])
multi = {r: dict(c) for r, c in lev.items() if len(c) > 1 or 0 not in c}
print("rooms with cells off their floor level (offset from box y0: count):", len(multi))
for r, c in sorted(multi.items()):
    print("   %-16s %s" % (r, dict(sorted(c.items()))))

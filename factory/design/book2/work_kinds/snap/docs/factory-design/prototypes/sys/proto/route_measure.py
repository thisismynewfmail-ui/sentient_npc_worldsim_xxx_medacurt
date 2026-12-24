"""Portal-graph routing measured with real nav.PathSearch: legs vs direct searches (scratch)."""
import sys, time, math, heapq, collections
sys.path.insert(0, ".")
import check, gen2, walk
from sentient.ai import nav
from grid import B

size = sys.argv[1] if len(sys.argv) > 1 else "large"
h = check.build(1234, "harvest", size)
plan = check.plan_of(h)
w = walk.World(plan)
g = h.g
boxx = (g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)
edges = {}
start = (29, 1, -1)
R = walk.nav_reach(w, start, boxx, keys=True, edges=edges)

rooms = {k: v for k, v in h.rooms.items()}
vol = {k: (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1) for k, v in rooms.items() for b in [v["box"]]}
order = sorted(rooms, key=lambda k: vol[k])

def room_of(c):
    x, y, z = c
    for k in order:
        b = rooms[k]["box"]
        if b[0] <= x <= b[3] and b[1] - 1 <= y <= b[4] and b[2] <= z <= b[5]:
            return k
    return "surface" if y >= 0 else "misc"

rm = {c: room_of(c) for c in R}
# rings split into 8 arcs (a leg never runs half way round a ring)
for c, r_ in list(rm.items()):
    if r_ and (r_.startswith("throat_") or r_.startswith("landing_")):
        a = math.atan2(c[2] + 0.5 - 30, c[0] + 0.5 - 30)
        rm[c] = "%s#%d" % (r_, int(((a + math.pi) / (2 * math.pi)) * 8) % 8)
    elif r_ == "surface":
        rm[c] = "surface#%d%d" % (int(c[0] >= 30), int(c[2] >= 30))
# unnamed cells (connectors) join the nearest named room over the walk's own moves
named = collections.deque(c for c in R if rm[c] != "misc")
adj = collections.defaultdict(list)
for b_, srcs in edges.items():
    for a_ in srcs:
        adj[a_].append(b_)
        adj[b_].append(a_)
while named:
    c = named.popleft()
    for q in adj[c]:
        if rm.get(q) == "misc":
            rm[q] = rm[c]
            named.append(q)
print("misc left:", sum(1 for v in rm.values() if v == "misc"))
portals = collections.defaultdict(list)          # (ra, rb) -> [cells on rb's side]
for b_, srcs in edges.items():
    for a_ in srcs:
        ra, rb = rm.get(a_), rm.get(b_)
        if ra != rb and ra and rb:
            portals[(ra, rb)].append(b_)
pts = {}
for (ra, rb), cells in portals.items():
    cells = sorted(set(cells))
    c = cells[len(cells) // 2]
    pts[(ra, rb)] = c
by_room = collections.defaultdict(list)
for (ra, rb), c in pts.items():
    by_room[ra].append(((ra, rb), c))
    by_room[rb].append(((ra, rb), c))
print("rooms with cells:", len(set(rm.values())), "portals:", len(pts))

def route(a, b):
    """Dijkstra over portal points: nodes = 'S', 'G' and every portal point; edges between points sharing a room."""
    ra, rb = rm[a], rm[b]
    node_room = {}
    for (pk, pc) in [(k, c) for k, c in pts.items()]:
        node_room.setdefault(pc, set()).update(pk)
    room_nodes = collections.defaultdict(list)
    for pc, rs in node_room.items():
        for r_ in rs:
            room_nodes[r_].append(pc)
    dist = {a: 0.0}
    prev = {}
    pq = [(0.0, a)]
    done = set()
    while pq:
        d, cell = heapq.heappop(pq)
        if cell in done:
            continue
        done.add(cell)
        if cell == b:
            break
        rs = {ra} if cell == a else node_room.get(cell, set())
        for r_ in rs:
            nbrs = list(room_nodes[r_]) + ([b] if r_ == rb else [])
            for q in nbrs:
                nd = d + math.dist(cell, q)
                if nd < dist.get(q, 1e18):
                    dist[q] = nd
                    prev[q] = cell
                    heapq.heappush(pq, (nd, q))
    if b not in dist:
        return None
    path = [b]
    while path[-1] != a:
        path.append(prev[path[-1]])
    path.reverse()
    return dist[b], tuple(["S"] + path[1:-1]), None


class Keys:
    def __call__(self, x, y, z):
        return 0.0
    def keys(self, x, y, z):
        return True

def leg_cost(a, b, cap=200000):
    ps = nav.PathSearch(w, a, b, max_nodes=cap, cost_fn=Keys(), near=1.2)
    res = ps.run()
    return ps.expanded, (len(res) if res else None)

goals = []
for kind in ("galvanic", "galley", "somnarium", "cocoon", "orrery", "nexus", "shelfward", "carousel", "yoke", "mindseye"):
    d = next((d for d in h.devices if d["kind"] == kind), None)
    if d:
        goals.append((kind, tuple(d["stand"])))
for what, gcell in goals:
    if gcell not in R:
        print(what, "stand not reached"); continue
    r = route(start, gcell)
    if r is None:
        print(what, "no route"); continue
    dist_, key, _ = r
    legs = [start] + list(key[1:]) + [gcell]
    t0 = time.time()
    costs = [leg_cost(legs[i], legs[i + 1]) for i in range(len(legs) - 1)]
    tl = time.time() - t0
    t0 = time.time()
    direct = leg_cost(start, gcell, cap=400000)
    td = time.time() - t0
    mx = max(c[0] for c in costs)
    print("%-10s %2d legs, route %.0f m; per leg max %5d nodes, sum %6d (%.2f s) | direct %6d nodes, %s steps (%.2f s)" % (
        what, len(costs), dist_, mx, sum(c[0] for c in costs), tl, direct[0], direct[1], td))
    print("     legs:", [(c[0], c[1]) for c in costs])
# escapes: from deep places to the gate inside (29, 1, 3)
gate_in = (29, 1, 3)
for what, gcell in goals[:4]:
    r = route(gcell, gate_in)
    if r is None:
        continue
    dist_, key, _ = r
    legs = [gcell] + list(key[1:]) + [gate_in]
    costs = [leg_cost(legs[i], legs[i + 1]) for i in range(len(legs) - 1)]
    print("escape from %-10s %2d legs, max %5d nodes, sum %6d; legs: %s" % (what, len(costs), max(c[0] for c in costs),
          sum(c[0] for c in costs), [c[0] for c in costs]))

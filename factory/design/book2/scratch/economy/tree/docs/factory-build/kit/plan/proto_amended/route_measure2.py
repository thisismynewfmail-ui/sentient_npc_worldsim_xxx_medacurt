"""The designed portal graph (19.1: rooms split <= 24, rings 16 arcs, landings 8, levels, flights) measured with the
real nav.PathSearch: per-leg nodes vs the leg-budget formula, escapes, segment/portal counts, BFS time (scratch)."""
import sys, time, math, heapq, collections
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/sys/proto")
import check, walk
from sentient.ai import nav
from grid import B

size = sys.argv[1] if len(sys.argv) > 1 else "large"
doctrine = sys.argv[2] if len(sys.argv) > 2 else "harvest"
h = check.build(1234, doctrine, size)
plan = check.plan_of(h)
w = walk.World(plan)
g = h.g
boxx = (g.x0 + 1, g.x0 + g.nx - 2, g.z0 + 1, g.z0 + g.nz - 2)
edges = {}
start = (29, 1, -1)
t0 = time.time()
R = walk.nav_reach(w, start, boxx, keys=True, edges=edges)
t_bfs = time.time() - t0

rooms = dict(h.rooms)
vol = {k: (b[3] - b[0] + 1) * (b[4] - b[1] + 1) * (b[5] - b[2] + 1) for k, v in rooms.items() for b in [v["box"]]}
order = sorted(rooms, key=lambda k: vol[k])


def room_of(c):
    x, y, z = c
    for k in order:
        b = rooms[k]["box"]
        if b[0] <= x <= b[3] and b[1] - 1 <= y <= b[4] and b[2] <= z <= b[5]:
            return k
    return "surface" if y >= 0 else None


def on_stairs(c):
    b = w.get(c[0], c[1] - 1, c[2])
    return bool(b) and B.SHAPE[b] == "stairs"


def seg_of(c, r_):
    x, y, z = c
    if r_.startswith("throat_") or r_.startswith("landing_"):
        n = 16 if r_.startswith("throat_") else 8
        a = math.atan2(z + 0.5 - 30, x + 0.5 - 30)
        return "%s#a%d" % (r_, int(((a + math.pi) / (2 * math.pi)) * n) % n)
    if r_ == "surface":
        return "surface#%d%d" % (int(x >= 30), int(z >= 30))
    b = rooms[r_]["box"]
    lx, lz = b[3] - b[0] + 1, b[5] - b[2] + 1
    piece = 0
    if max(lx, lz) > 24:
        L = max(lx, lz)
        n = -(-L // 24)
        off = (x - b[0]) if lx >= lz else (z - b[2])
        piece = off * n // L
    lev = "" if y <= b[1] + 1 else "^%d" % y
    return "%s#%d%s" % (r_, piece, lev)


rm = {}
for c in R:
    r_ = room_of(c)
    rm[c] = seg_of(c, r_) if r_ else None
# stair flights: connected stair cells (over the walk's own moves) form one segment each
adj = collections.defaultdict(list)
for b_, srcs in edges.items():
    for a_ in srcs:
        adj[a_].append(b_)
        adj[b_].append(a_)
fl = 0
seen_f = set()
for c in R:
    if c in seen_f or not on_stairs(c):
        continue
    fl += 1
    comp = [c]
    seen_f.add(c)
    dq = collections.deque([c])
    while dq:
        q = dq.popleft()
        for n_ in adj[q]:
            if n_ not in seen_f and on_stairs(n_):
                seen_f.add(n_)
                comp.append(n_)
                dq.append(n_)
    for q in comp:
        rm[q] = "flight%d" % fl
# unnamed cells (connectors) join the nearest named segment over the walk's own moves
named = collections.deque(c for c in R if rm[c] is not None)
while named:
    c = named.popleft()
    for q in adj[c]:
        if q in rm and rm[q] is None:
            rm[q] = rm[c]
            named.append(q)
left = sum(1 for v in rm.values() if v is None)
portals = collections.defaultdict(list)
for b_, srcs in edges.items():
    for a_ in srcs:
        ra, rb = rm.get(a_), rm.get(b_)
        if ra != rb and ra and rb:
            portals[(ra, rb)].append(b_)
pts = {}
for (ra, rb), cells in portals.items():
    cells = sorted(set(cells))
    pts[(ra, rb)] = cells[len(cells) // 2]
node_room = {}
for pk, pc in pts.items():
    node_room.setdefault(pc, set()).update(pk)
room_nodes = collections.defaultdict(list)
for pc, rs in node_room.items():
    for r_ in rs:
        room_nodes[r_].append(pc)
segs = set(v for v in rm.values() if v)
print("%s %s: BFS %.2f s, %d cells; %d segments (%d flights), %d portals (directed), unassigned %d" % (
    size, doctrine, t_bfs, len(R), len(segs), fl, len(pts), left))


def route(a, b):
    ra, rb = rm[a], rm[b]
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
    return dist[b], path


class Keys:
    def __call__(self, x, y, z):
        return 0.0

    def keys(self, x, y, z):
        return True


def budget(a, b):
    return max(400, min(3000, 60 * (abs(a[0] - b[0]) + abs(a[2] - b[2]) + 2 * abs(a[1] - b[1])) + 200))


def leg_cost(a, b, cap=200000):
    ps = nav.PathSearch(w, a, b, max_nodes=cap, cost_fn=Keys(), near=1.2)
    res = ps.run()
    return ps.expanded, (len(res) if res else None)


over = []
worst = 0
kinds = ("galvanic", "galley", "somnarium", "cocoon", "orrery", "nexus", "shelfward", "carousel", "yoke", "mindseye",
         "stepmill", "palate", "spinneret", "thorn", "lavage", "lung", "ignition", "drover", "inmost", "arbour")
goals = []
for kind in kinds:
    d = next((d for d in h.devices if d["kind"] == kind), None)
    if d and tuple(d["stand"]) in R:
        goals.append((kind, tuple(d["stand"])))
nlegs = []
for what, gcell in goals:
    r = route(start, gcell)
    if r is None:
        print(what, "no route")
        continue
    dist_, path = r
    costs = []
    for i in range(len(path) - 1):
        e, n = leg_cost(path[i], path[i + 1])
        costs.append(e)
        if e > budget(path[i], path[i + 1]):
            over.append((what, path[i], path[i + 1], e, budget(path[i], path[i + 1])))
    direct = leg_cost(start, gcell, cap=400000)
    worst = max(worst, max(costs))
    nlegs.append(len(costs))
    print("%-10s %2d legs, %4.0f m; per leg max %4d, sum %5d | direct %6d" % (what, len(costs), dist_, max(costs),
                                                                            sum(costs), direct[0]))
gate_in = (29, 1, 3)
ew = 0
for what, gcell in goals:
    if gcell[1] > -30:
        continue
    r = route(gcell, gate_in)
    if r is None:
        continue
    dist_, path = r
    costs = [leg_cost(path[i], path[i + 1])[0] for i in range(len(path) - 1)]
    for i in range(len(path) - 1):
        if costs[i] > budget(path[i], path[i + 1]):
            over.append(("escape " + what, path[i], path[i + 1], costs[i], budget(path[i], path[i + 1])))
    ew = max(ew, max(costs))
    print("escape from %-10s %2d legs, max %4d, sum %5d" % (what, len(costs), max(costs), sum(costs)))
print("SUMMARY %s %s: goals %d, legs %d-%d, worst leg %d, worst escape leg %d, legs over budget %d" % (
    size, doctrine, len(goals), min(nlegs), max(nlegs), worst, ew, len(over)))
for o in over[:10]:
    print("  over:", o)

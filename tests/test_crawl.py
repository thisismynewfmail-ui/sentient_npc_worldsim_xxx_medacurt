"""Getting about where nobody can walk: hands and knees (ai/nav.py), and whether they will.

    python tests/test_crawl.py          (a few seconds; no server)

A room of stone with one way out of it, tried by the search and then by a body that has to go through it with the real collision:
a hole one block high in the floor's own course, the same hole a block up, a tunnel of them, a hole with a slab in it (too low for
anybody), a door as well as a hole. And who is willing: a child, somebody in their best, heavy with child, old, a machine.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from sentient.ai import nav                                                # noqa: E402
from sentient.world import blocks as B                                     # noqa: E402

STONE, DOOR = B.bid("stone"), next(b["id"] for b in B.BLOCKS if B.SHAPE[b["id"]] == "door")
SLAB = next(b["id"] for b in B.BLOCKS if B.SHAPE[b["id"]] == "slab")
fails = []


def check(name, ok, more=""):
    print(("ok    " if ok else "FAIL  ") + name + (("  - " + str(more)) if more and not ok else ""))
    if not ok:
        fails.append(name)


class Room:
    """Stone floor at y 9; a wall across z = 0, four high; whatever the test puts in it."""
    def __init__(self, thick=1):
        self.b, self.m, self.nav_cache, self.chunks = {}, {}, {}, {(x, z): 1 for x in range(-3, 3) for z in range(-3, 3)}
        for x in range(-12, 13):
            for z in range(-12, 13):
                self.b[(x, 9, z)] = STONE
        for x in range(-12, 13):
            for y in range(10, 14):
                for z in range(thick):
                    self.b[(x, y, z)] = STONE

    def get(self, x, y, z):
        return self.b.get((x, y, z), 0)

    def get_meta(self, x, y, z):
        return self.m.get((x, y, z), 0)

    def set(self, x, y, z, bid, meta=0, by=None):
        self.b[(x, y, z)], self.m[(x, y, z)] = bid, meta
        self.nav_cache.clear()


class Body:
    def __init__(self, pos):
        self.pos, self.vel, self.on_ground, self.yaw, self.crouch, self.crawl, self.id = list(pos), [0.0, 0.0, 0.0], True, 0.0, False, False, "t"


def cost(crawl):
    f = lambda x, y, z: 0.0                                                # noqa: E731
    f.crawl = crawl
    return f


def walk(w, path, secs=40.0, dt=0.05):
    """Walk it: (arrived?, lowest room they needed, did they ever stand in stone, seconds)"""
    m, e, low, bad, t = nav.Mover(path, 1.8), Body((path[0][0] + 0.5, path[0][3], path[0][2] + 0.5)), 9.0, 0, 0.0
    while t < secs:
        r = m.step(e, w, dt)
        t += dt
        low = min(low, nav.height_of(e))
        if nav.collides(w, [e.pos[0], e.pos[1] + 0.02, e.pos[2]], w=nav.W_HALF - 0.02, h=nav.height_of(e) - 0.04):
            bad += 1
        if r == "arrived":
            return True, low, bad, t, e
        if r == "stuck":
            return False, low, bad, t, e
    return False, low, bad, t, e


A, Z = (0, 10, -4), (0, 10, 5)
# ---- a hole on the floor, one block high
for name, holes, thick in (("a hole at the floor", [(0, 10)], 1), ("a tunnel three deep", [(0, 10)], 3), ("a hole a block up", [(0, 11)], 1), ("a tunnel a block up", [(0, 11)], 3)):
    w = Room(thick)
    for x, y in holes:
        for z in range(thick):
            w.b[(x, y, z)] = 0
    check(name + ": no way through on foot", nav.find_path(w, A, Z, cost_fn=cost(None)) is None)
    w.nav_cache.clear()
    p = nav.find_path(w, A, Z, cost_fn=cost(2.4))
    check(name + ": found on hands and knees", bool(p) and any("crawl" in c[4] for c in p), p)
    if p:
        ok, low, bad, t, e = walk(w, p)
        check(name + ": they get through it", ok, (e.pos, t))
        check(name + ": down on their knees for it, and up again after", low == nav.CRAWL_H and not e.crawl and not e.crouch, (low, e.crawl))
        check(name + ": never through the stone", bad == 0, bad)
        check(name + ": down only where it is low", sum("crawl" in c[4] for c in p) == thick, [c[4] for c in p])
# ---- out again from inside it
w = Room(3)
for z in range(3):
    w.b[(0, 10, z)] = 0
p = nav.find_path(w, (0, 10, 1), Z, cost_fn=cost(2.4))
check("out of a crawlspace they are already in", bool(p) and p[0][4] == "crawl", p)
# ---- too low for anybody
w = Room()
w.b[(0, 10, 0)] = SLAB
check("half a block is too low", nav.find_path(w, A, Z, cost_fn=cost(0.4)) is None)
# ---- a door is better, unless it is a long way round
w = Room()
w.b[(0, 10, 0)] = 0
w.b[(3, 10, 0)] = w.b[(3, 11, 0)] = DOOR
p = nav.find_path(w, A, Z, cost_fn=cost(2.4))
check("with a door close by, the door", bool(p) and not any("crawl" in c[4] for c in p), [c[4] for c in p or []])
w = Room()
w.b[(0, 10, 0)] = 0
w.b[(11, 10, 0)] = w.b[(11, 11, 0)] = DOOR
p = nav.find_path(w, A, Z, cost_fn=cost(0.8))
check("in a hurry and the door far off, the hole", bool(p) and any("crawl" in c[4] for c in p), [c[4] for c in p or []])
# ---- what ducked before still only ducks
w = Room()
w.b[(0, 10, 0)] = 0
w.b[(0, 11, 0)] = SLAB
w.m[(0, 11, 0)] = 1
r = nav.node_ok(w, 0, 10, 0)
if r and r[1] < nav.STAND_H:
    p = nav.find_path(w, A, Z, cost_fn=cost(2.4))
    check("a low lintel is ducked under, not crawled", bool(p) and any("duck" in c[4] for c in p) and not any("crawl" in c[4] for c in p), p)

# ---- who will
import random                                                              # noqa: E402
from sentient.life.npc import NPC, make_npc                                # noqa: E402
from sentient.sim.npcs import NPCManager                                   # noqa: E402


class M:
    threat_of = staticmethod(lambda n: None)


town = {"id": "t", "name": "T", "culture": "hearth", "tech": 0.6, "wealth": 0.5}


def person(age, seed=4, **kw):
    n = NPC(make_npc(random.Random(seed), "p%d_%d" % (age, seed), town, None, sex="f", age=age, wealth_tier=2))
    for k, v in kw.items():
        setattr(n, k, v)
    return n


C = lambda n: NPCManager.crawl_cost(M(), n)                                # noqa: E731
kid, grown = C(person(8)), C(person(30))
check("a child thinks nothing of it", kid is not None and grown is not None and kid < grown, (kid, grown))
check("nor does anybody with something after them", C(person(30, combat="x")) < grown * 0.5)
check("not heavy with child", C(person(30, preg=0.8)) is None)
check("not at ninety", C(person(90)) is None)
m = person(30)
m.d["android"] = {"cls": "x"}
check("a machine keeps to its own ways", C(m) is None)
a, k = person(30), person(6)
check("their eyes are where they are drawn", 0.79 < a.eye_height() / a.phen["height"] < 0.84 and 0.72 < k.eye_height() / k.phen["height"] < 0.79, (a.eye_height(), k.eye_height()))
a.crawl = True
check("and near the ground on hands and knees", a.eye_height() < 0.75)
print("%d failed" % len(fails))
sys.exit(1 if fails else 0)

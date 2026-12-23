"""Probe 8: two women shut in the same pen, one knowing a door rumour.  In the world (the player near) the background
pass skips their pair ("their minds do it") - do their minds pass the rumour?  Out of the world the pass does (q)."""
import os, sys, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_minds2 as M2
import test_hollow_captive_mind as CMT
from sentient.hollow import social as SOC, kindspec as KS, captive_mind as CM
GH = KS.GAME_HOUR

def setup(in_world, seed):
    H = M2.fresh_cm_world(seed)
    hive = H.hives["h1"]
    pen = hive["pens"][0]
    a = CMT.person(H, "pa", random.Random(1)); b = CMT.person(H, "pb", random.Random(2))
    c = pen["cells"][0]
    for n in (a, b):
        n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 3000, "how": "grab", "stage": "pen", "items": 0, "known": {}}
        H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
        n.pos = [c[0] + 0.5, c[1], c[2] + 0.5]
    pen["occ"] = [a.id, b.id]
    hive["captives"] = [a.id, b.id]
    for x, y in ((a, b), (b, a)):
        s = SOC.soc_of(H, x.id); s["ties"][y.id] = 0.6; s["tt"][y.id] = H.now(); s["seed"] = 1.0
    rid = SOC.learn(H, hive, a.id, "door", at=[1, 2, 3], s=0.9)
    if not in_world:
        for n in (a, b):
            H.s.npcs.active.pop(n.id, None)
    return H, hive, a, b, rid

for in_world in (True, False):
    got = 0
    for trial in range(20):
        H, hive, a, b, rid = setup(in_world, 100 + trial)
        hive["gen"] = 1
        SOC.ensure(hive)["bt"] = H.now()
        for sec in range(int(2 * GH)):                      # two game hours of seconds
            H.s.clock.t += 1.0
            now = H.now()
            if in_world:
                for n, o in ((a, b), (b, a)):
                    cm = CM._cm(n)
                    SOC.loose_tick(H, n, hive, cm, [(o.id, 0.8, False, False)], now)
            else:
                SOC.maybe_step(H, hive, now)
        got += 1 if SOC.knows(H, b.id, "door", 0.01, hive) > 0 else 0
    print("%-14s: the rumour reached her pen-mate in %d of 20 runs over two game hours" % ("in the world" if in_world else "out of it", got))

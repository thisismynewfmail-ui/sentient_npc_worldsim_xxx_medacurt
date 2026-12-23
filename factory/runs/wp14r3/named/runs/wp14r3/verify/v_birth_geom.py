"""wp14r3-v: does the cheap circle in front of the exact test (HollowManager.minor_zones, then route.minor_hive's own)
hold every place the exact test (inside, MINOR_PAD round it) counts?  For real v2 plans of every size and doctrine: the
farthest corner of every room's box and of the compound with the pad on, against the circle; and points round the outline
asked both ways (hive_or_pad against inside alone).  Run from a tree's root: hrun wp14r3-v light 900 <this file> [seeds]"""
import math
import os
import random
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
from sentient.hollow import hive_gen2 as G2, route as RT       # noqa: E402
from sentient.hollow.manager import HollowManager              # noqa: E402
from sentient.sim.npcs import NPCManager                       # noqa: E402


class H:
    minor_zones = HollowManager.minor_zones
    inside = HollowManager.inside

    def __init__(self):
        self.hives, self.plans = {}, {}


class S:
    pass


bad = 0
seeds = [int(a) for a in sys.argv[1:] if a.isdigit()] or [1234, 77]
rng = random.Random(5)
worst = None
for seed in seeds:
    for size in G2.SIZES:
        for doc in ("harvest", "labor", "archive", "transport", "choir"):
            got = G2.build_meta_and_cover(seed, doc, size)
            plan = got["meta"]
            h = H()
            hx, hy, hz = 1000, 60, 1000
            hive = {"id": "h1", "x": hx, "y": hy, "z": hz, "gen": 2, "r": float(plan["radius"]), "half": int(plan["half"]), "rot": 0}
            h.hives["h1"], h.plans["h1"] = hive, plan
            g = RT.graph(h, hive)
            if g is None:
                print("FAIL no graph for", size, doc)
                bad += 1
                continue
            m = object.__new__(NPCManager)
            m.s = S()
            m.s.hollow = h
            (_i, zx, zz, zr), = h.minor_zones()
            r2 = float(hive["r"]) + RT.MINOR_PAD + 30.0
            far, what = 0.0, None
            boxes = [("compound", (0, 0, 59, 59))] + [(k, (r["box"][0], r["box"][2], r["box"][3], r["box"][5]))
                                                      for k, r in (g.rooms.items() if isinstance(g.rooms, dict) else enumerate(g.rooms))]
            for k, (x0, z0, x1, z1) in boxes:
                for x in (x0 - 8, x1 + 9):
                    for z in (z0 - 8, z1 + 9):
                        d = math.hypot(x - 30, z - 30)
                        if d > far:
                            far, what = d, k
            # the same, asked both ways: every point near the outline of the exact test
            pts = dis = inn = 0
            for _ in range(60000):
                a, d = rng.random() * 2 * math.pi, rng.random() * (zr + 25.0)
                p = [hx + 0.5 + math.cos(a) * d, hy + rng.choice((1.0, 1.0, -8.0, -18.0, -28.0, 6.0)), hz + 0.5 + math.sin(a) * d]
                pts += 1
                e = bool(h.inside(hive, p, RT.MINOR_PAD))
                c = NPCManager.hive_or_pad(m, p) is not None
                inn += e
                dis += e != c
            ok = far < min(zr, r2) and dis == 0 and inn > 100
            bad += not ok
            slack = min(zr, r2) - far
            worst = slack if worst is None else min(worst, slack)
            print("%s seed %d %s/%s: reach %.1f, circle %.1f, farthest corner with the pad %.1f (%s), slack %.1f; %d points, %d in, %d disagree"
                  % ("ok  " if ok else "FAIL", seed, size, doc, hive["r"], min(zr, r2), far, what, slack, pts, inn, dis), flush=True)
print("%s: least slack %.1f" % ("ALL OK" if not bad else "%d FAILED" % bad, worst if worst is not None else -1))
sys.exit(1 if bad else 0)

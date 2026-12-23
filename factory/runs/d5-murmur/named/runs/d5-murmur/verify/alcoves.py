"""The cells round the murmur's anchor in real generated hives, in the kind's own frame (rows: z from the back (+) to the front (-); columns: x -2..+2)."""
import os, sys, collections
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
from sentient.world import blocks as B
from sentient.hollow.devices import yaw_of
import math
seen = collections.OrderedDict()
for size in ("small", "medium", "large"):
    for doc in ("labor", "archive", "choir"):
        plan = G2.build_hive2(1234, doc, size)
        cells = G2.overlay(plan, present=(lambda s: not s["id"].startswith("grow:")), standins=True)
        world = W.World(plan["grid"], plan["columns"], plan["y_max"], overlay=cells)
        nm = lambda x, y, z: (lambda b: "?" if b is None else str(B.NAME[b]) if hasattr(B, "NAME") else str(b))(world.get(x, y, z))
        ds = [d for d in plan["devices"] if d["kind"] == "murmur"] + [a["spec"] for a in plan["alcoves"] if a.get("spec") and a["spec"].get("kind") == "murmur"]
        for d in ds:
            yaw = yaw_of(d.get("f", 0)); c, s = round(math.cos(yaw)), round(math.sin(yaw)); a = d["a"]
            t = []
            for y in range(-1, 5):
                for z in (1, 0, -1, -2, -3):
                    t.append(" ".join("%-14s" % nm(a[0] + x * c + z * s, a[1] + y, a[2] - x * s + z * c)[:14] for x in (-2, -1, 0, 1, 2)))
            st = d.get("stand"); dx, dz = (st[0] - a[0] - .5, st[2] - a[2] - .5) if st else (0, 0)
            seen.setdefault(tuple(t), []).append((size, doc, d.get("f"), "stand in frame x %.2f z %.2f" % (dx * c - dz * s, dx * s + dz * c), st and st[1] - a[1]))
for t, w in seen.items():
    print(w)
    for i, r in enumerate(t):
        if i % 5 == 0: print(" y", i // 5 - 1)
        print("   z %+d  %s" % ((1, 0, -1, -2, -3)[i % 5], r))

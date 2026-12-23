"""Solid cells of the generated hive inside the spinneret's drawn box (local x right, y up, z back), and other devices near."""
import os, sys, collections
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as WK
from sentient.world import blocks as B
nm = lambda b: "?" if b is None else B.NAME[b] if hasattr(B, "NAME") else str(b)
agg = collections.Counter()
for size in ("small", "medium", "large"):
    for doc in ("harvest", "labor"):
        plan = G2.build_hive2(1234, doc, size)
        cells = G2.overlay(plan, present=(lambda s: not s["id"].startswith("grow:")), standins=True)
        w = WK.World(plan["grid"], plan["columns"], plan["y_max"], overlay=cells)
        ds = [(d, "built") for d in plan["devices"] if d["kind"] == "spinneret"] + [(a["spec"], "alcove") for a in plan["alcoves"] if (a.get("spec") or {}).get("kind") == "spinneret"]
        for d, how in ds:
            a, s = d["a"], d["stand"]; f = (s[0] - a[0], s[2] - a[2]); r = (-f[1], f[0])
            hit = []
            for x in (-1, 0, 1):
                for y in range(0, 5):
                    for z in (-1, 0, 1):          # local z +1 is behind
                        c = (a[0] + r[0] * x - f[0] * z, a[1] + y, a[2] + r[1] * x - f[1] * z)
                        b = w.get(*c)
                        if (b is None or b) and (x, y, z) != (0, 0, 0): hit.append(((x, y, z), nm(b)))
            near = [o["kind"] for o, _ in ds if o is not d and abs(o["a"][0] - a[0]) + abs(o["a"][2] - a[2]) < 4]
            oth = [(o["kind"], [o["a"][i] - a[i] for i in range(3)]) for o in plan["devices"] if o is not d and max(abs(o["a"][i] - a[i]) for i in range(3)) <= 2]
            key = (how, d.get("hall") or d.get("room"), str(hit))
            agg[key] += 1
            if agg[key] == 1: print(size, doc, how, d.get("hall") or d.get("room"), a, "f", d.get("f"), "stand", s, "\n   solid:", hit, "\n   next to:", near, oth)

"""Real cells round the Carillon in generated hives, and which vertices of its model stand in a solid one."""
import os, sys, json, collections
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
from sentient.world import blocks as B
name = lambda b: "?" if b is None else B.NAME[b] if hasattr(B, "NAME") else str(b)
out = {}
for size in ("small", "medium", "large"):
    for doc in ("harvest", "transport"):
        plan = G2.build_hive2(1234, doc, size)
        cells = G2.overlay(plan, present=(lambda s: not s["id"].startswith("grow:")), standins=True)
        world = W.World(plan["grid"], plan["columns"], plan["y_max"], overlay=cells)
        d = next(d for d in plan["devices"] if d["kind"] == "carillon")
        a = d["a"]
        print("==", size, doc, {k: d.get(k) for k in ("a", "f", "stand", "peal", "fp", "built")})
        g = []
        for y in range(-1, 11):
            print(" y+%d" % y)
            for z in range(-4, 5):
                row = []
                for x in range(-4, 5):
                    b = world.get(a[0] + x, a[1] + y, a[2] + z)
                    n = name(b)
                    row.append((n or "?")[:13] if b else ".")
                    if b: g.append([x, y, z, n])
                print("   z%+d " % z + " ".join("%-13s" % r for r in row))
        out[size + "_" + doc] = g
json.dump(out, open(sys.argv[1], "w"))

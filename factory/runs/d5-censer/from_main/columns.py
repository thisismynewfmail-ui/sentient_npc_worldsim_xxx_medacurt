"""Where a censer hangs in real generated hives: the free column over and under `hang`, its reach to walls, its console."""
import os, sys, collections, json
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G2
from sentient.hollow.hive2 import walk as W
from sentient.world import blocks as B
seen = set()
for size in ("small", "medium", "large"):
    for doc in ("harvest", "labor", "archive", "transport", "choir"):
        plan = G2.build_hive2(1234, doc, size)
        cells = G2.overlay(plan, present=(lambda s: not s["id"].startswith("grow:")), standins=True)
        world = W.World(plan["grid"], plan["columns"], plan["y_max"], overlay=cells)
        name = lambda x, y, z: (lambda b: "?" if b is None else B.NAME[b] if hasattr(B, "NAME") else str(b))(world.get(x, y, z))
        solid = lambda x, y, z: (lambda b: b is None or bool(b))(world.get(x, y, z))
        ds = [d for d in plan["devices"] if d["kind"] == "censer"]
        al = [a for a in plan["alcoves"] if a.get("spec") and a["spec"].get("kind") == "censer"]
        print("==", size, doc, "censers", len(ds), "slots", len(al))
        for d in ds + [a["spec"] for a in al]:
            h, a = d.get("hang"), d["a"]
            key = (size, tuple(h), tuple(a))
            if key in seen:
                continue
            seen.add(key)
            x, y, z = [int(v) for v in h]
            up = 0
            while up < 16 and not solid(x, y + up, z):
                up += 1
            dn = 0
            while dn < 16 and not solid(x, y - dn, z):
                dn += 1
            def reach(yy, dx, dz):
                n = 1
                while n < 14 and not solid(x + dx * n, yy, z + dz * n):
                    n += 1
                return n
            print("  a", a, "f", d.get("f"), "stand", d.get("stand"), "hall", d.get("hall") or d.get("room"), "hang", h, "built", d.get("built", "slot"), "var", d.get("var"))
            print("    ceiling: first solid %d above hang (y %d: %s); floor: first solid %d below (y %d: %s)" % (up, y + up, name(x, y + up, z), dn, y - dn, name(x, y - dn, z)))
            for yy in range(y + up - 1, y - dn, -1):
                print("    y %4d  reach -x %2d +x %2d -z %2d +z %2d   2x2 below solid: %s" % (yy, reach(yy, -1, 0), reach(yy, 1, 0), reach(yy, 0, -1), reach(yy, 0, 1),
                      [name(x + i, yy, z + k) for i in (0, 1) for k in (0, 1)] if yy > y else ""))
            ax, ay, az = a
            cu = 1
            while cu < 16 and not solid(ax, ay + cu, az):
                cu += 1
            print("    console column: first solid %d above its anchor (y %d: %s); its back cell %s / %s" % (cu, ay + cu, name(ax, ay + cu, az),
                  [name(ax - 1, ay + k, az) for k in range(0, 7)], [name(ax + 1, ay + k, az) for k in range(0, 7)]))
            print("    over the anchor:", [name(ax, ay + k, az) for k in range(0, 9)])

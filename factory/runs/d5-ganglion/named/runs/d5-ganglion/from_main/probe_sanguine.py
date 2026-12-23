"""What lies behind the Sanguine Hall's Ganglion knot: (61, -25, 18) facing E.  Prints which rooms hold the cells behind
it, for every doctrine and size that lays the bay out, and whether the bay joins the two spaces."""
import os, sys
sys.path.insert(0, os.getcwd())
from sentient.hollow import hive_gen2 as G
from sentient.hollow.hive2 import grid as GR
AIR = getattr(GR, "AIR", 0)
for doc, size in (("choir", "large"), ("choir", "medium"), ("harvest", "large"), ("labor", "medium")):
    h = G.build(7, doc, size)
    g = h.g
    rows = []
    for x in (62, 61, 60, 59, 58, 57):
        rows.append("x=%d %s" % (x, "".join("." if g.get(x, -25, z) == AIR else "#" if g.get(x, -25, z) is not None else "~" for z in range(13, 24))))
    gan = [(d["id"], d["a"], d.get("var"), d.get("built")) for d in h.devices if d["kind"] == "ganglion"]
    rooms = []
    for k, r in h.rooms.items():
        b = r.get("box")
        if b and b[0] <= 60 <= b[3] and b[1] <= -25 <= b[4] and b[2] <= 17 <= b[5]:
            rooms.append((k, b))
    print(doc, size, "| z 13..23:", " / ".join(rows))
    print("   rooms holding (60,-25,17):", rooms, "| reach has (61,-25,18):", (61, -25, 18) in h.reach, "(60,-25,18):", (60, -25, 18) in h.reach)
    print("   ganglia:", gan)

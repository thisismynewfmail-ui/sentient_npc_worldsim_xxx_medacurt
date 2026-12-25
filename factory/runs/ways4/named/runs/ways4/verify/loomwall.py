import sys, json
sys.path.insert(0, sys.argv[1])
from sentient.hollow import hive_gen2 as G2
from sentient.world import blocks as B
reg = B.client_registry()
nm = lambda b: (reg[b].get("name"), reg[b].get("solid"), reg[b].get("shape")) if b else "."
for b in (454, 457, 460, 462, 463): print(b, nm(b))
plan = G2.build_hive2(1234, "harvest", "medium"); g = plan["grid"]
for did in ("loom:1", "orrery:3"):
    d = next(x for x in G2.specs_of(plan) if x["id"] == did); w, st = next((w, s) for w in plan["ways"] for s in w["st"] if s["dev"] == did)
    print(did, "a", d["a"], "f", d["f"], "stand", d["stand"], "room", d["room"], "station", st, "pts", w["pts"][:9])
    x, y, z = d["a"]
    if did == "loom:1":
        for zz in range(z - 8, z + 4): print("z", zz, "".join("#" if g.get(x, y + k, zz) else "." for k in range(0, 13)))
    else:
        for xx in range(x - 6, x + 8): print("x", xx, "".join("#" if g.get(xx, y + k, z) else "." for k in range(0, 13)))

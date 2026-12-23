"""Every device kind's keep-out box in its own frame (facing north: -z is forward, the anchor cell's floor centre the origin), over all doctrines and sizes."""
import os, sys, json
sys.path.insert(0, os.getcwd()); sys.dont_write_bytecode = True
from sentient.hollow import hive_gen2 as G2
out = {}
todo = [("large", d, 4242) for d in ("harvest", "labor", "choir", "hatch", "synthesis")]
docs = getattr(G2, "DOCTRINES", None)
if docs: todo = [("large", d, 4242) for d in docs]
todo += [("medium", todo[0][1], 7), ("small", todo[0][1], 9)]
roomy = {}
for size, doc, seed in todo:
    try:
        plan = G2.build_hive2(seed, doc, size)
    except Exception as e:
        print("no", size, doc, e); continue
    for s in G2.specs_of(plan):
        if not s.get("fp"): continue
        ax, ay, az = s["a"]; f = int(s["f"]) & 3; b = s["fp"]
        x0, y0, z0, x1, y1, z1 = b[0] - ax - 0.5, b[1] - ay, b[2] - az - 0.5, b[3] + 1 - ax - 0.5, b[4] + 1 - ay, b[5] + 1 - az - 0.5
        # turn back by f quarter turns: world = R(f) kind; facing 0 -z, 1 +x, 2 +z, 3 -x
        def back(x, z):
            for _ in range((4 - f) & 3): x, z = -z, x
            return x, z
        p, q = back(x0, z0), back(x1, z1)
        r = [min(p[0], q[0]), y0, min(p[1], q[1]), max(p[0], q[0]), y1, max(p[1], q[1])]
        e = out.setdefault(s["kind"], {"n": 0, "lo": r[:], "hi": r[:], "set": {}})
        e["n"] += 1
        e["set"][tuple(r)] = e["set"].get(tuple(r), 0) + 1
        roomy.setdefault(s["kind"], set()).add(s.get("room"))
    print(size, doc, len(plan["devices"]), flush=True)
res = {}
for k, e in sorted(out.items()):
    bs = list(e["set"])
    u = [min(b[i] for b in bs) for i in range(3)] + [max(b[i] for b in bs) for i in range(3, 6)]
    res[k] = {"n": e["n"], "u": u, "sets": [[list(b), c] for b, c in sorted(e["set"].items(), key=lambda t: -t[1])[:6]], "rooms": sorted(str(r) for r in roomy[k])}
    print(k, e["n"], u, len(bs), sorted(str(r) for r in roomy[k])[:4])
json.dump(res, open(sys.argv[1], "w"), indent=0)

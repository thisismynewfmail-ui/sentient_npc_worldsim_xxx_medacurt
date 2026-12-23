"""tile geometry of a real plan per size, plus the server's seats: json"""
import sys, json, math
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/tests"); sys.dont_write_bytecode = True
from sentient.hollow import hive_gen2 as G2
from sentient.hollow import devices as D
import sentient.hollow.dev_lung as L
from sentient.hollow import kindspec as KS
out = {}
for size in ("small", "medium", "large"):
    plan = G2.build_hive2(3, size=size, blocks=False)
    s = [x for x in G2.specs_of(plan if isinstance(plan, dict) else plan[0]) if x.get("kind") == "lung"][0]
    k = L.Lung() if callable(L.Lung) else L.Lung
    dev = dict(s)
    b = [k.body_at(dev, i) for i in range(6)]
    dev["body"] = [list(p) + [y] for p, y in b]
    cls = [c for c in vars(D).values() if isinstance(c, type) and "geometry" in vars(c)][0]
    g = cls.geometry(None, {"size": size}, dev)
    out[size] = {"spec": {q: v for q, v in s.items() if q in ("a", "f", "hub", "sc", "R", "stand", "ax", "slots")}, "g": g}
print(json.dumps(out, default=str))

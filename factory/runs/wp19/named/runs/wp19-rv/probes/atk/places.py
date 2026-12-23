"""How many held places each hive has (all kinds the server knows), v1 and v2, against the crowd's 256 figures."""
import os, sys, json
sys.path.insert(0, sys.argv[1])
from sentient.hollow import hive_gen2
from sentient.hollow import devices as D
import inspect
try:
    from sentient.hollow import kindspec as K
    SP = K.SPECS
except Exception:
    SP = {}
def slots(kind, spec):
    s = (SP.get(kind) or {}).get("slots")
    if isinstance(s, int): return s
    k = D.KINDS.get(kind)
    return int(getattr(k, "slots", 1) or 0) if k is not None else 1
import collections
for size in ("small", "medium", "large"):
    for doc in ("harvest", "choir", "labor"):
        try:
            h = hive_gen2.build_hive2(777, doc, size, blocks=False)
        except Exception as e:
            print(size, doc, "error", e); continue
        devs = getattr(h, "devices", None) or (h.get("devices") if isinstance(h, dict) else None) or getattr(h, "devs", None)
        n = 0; c = collections.Counter(); unk = set()
        for d in (devs.values() if isinstance(devs, dict) else devs or []):
            kind = d.get("kind"); s = slots(kind, d)
            if d.get("sc"): s = max(s, len(d["sc"]))
            n += s; c[kind] += s
            if kind not in D.KINDS: unk.add(kind)
        print(size, doc, "devices", len(devs or ()), "places", n, "of kinds the server has today", sum(v for k, v in c.items() if k in D.KINDS), dict(c.most_common(8)))

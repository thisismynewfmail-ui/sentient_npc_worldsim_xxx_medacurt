"""Exploration: where the v2 plans place each kind (deck, room), over every size x doctrine: built and growth slots."""
import sys, json, time
sys.path.insert(0, ".")
from sentient.hollow import hive_gen2 as G2
out, grow, first = {}, {}, {}
t0 = time.time()
keys = None
for size in ("large", "medium", "small"):
    for doc in ("harvest", "labor", "archive", "transport", "choir"):
        pl = G2.build_hive2(1234, doc, size, blocks=False)
        if keys is None:
            keys = sorted(pl)
            print(keys)
            g = pl.get("grow") or pl.get("growth") or []
            print(type(g), (g[:2] if isinstance(g, list) else list(g.items())[:2]))
        for d in pl["devices"]:
            r = [d["deck"], d["room"]]
            L = first.setdefault(d["kind"], [])
            if r not in L:
                L.append(r)
            out.setdefault(d["kind"], {}).setdefault(size, {}).setdefault(doc, 0)
            out[d["kind"]][size][doc] += 1
print("time", round(time.time() - t0, 1))
json.dump({"rooms": first, "counts": out}, open(sys.argv[1], "w"), indent=0)
for k in sorted(first):
    print(k, first[k], {s: sorted(set(v.values())) for s, v in out[k].items()})

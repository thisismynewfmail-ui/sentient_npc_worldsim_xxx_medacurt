import sys, json, pickle
sys.path.insert(0, sys.argv[1])
from sentient.hollow import hive_gen2 as G2
out = sys.argv[2]
for size, doc in (("medium", "harvest"), ("large", "transport"), ("small", "choir")):
    plan = G2.build_hive2(1234, doc, size)
    devs = []
    for d in G2.specs_of(plan):
        t = G2.tile_of(d) if hasattr(G2, "tile_of") else None
        devs.append({k: v for k, v in d.items() if isinstance(v, (int, float, str, list, tuple, dict, type(None)))})
    g = G2.materialize(plan, G2.overlay(plan, present=lambda s: True, standins=True, tanks=True))
    json.dump({"devs": devs, "ways": plan["ways"], "halls": [{"id": h.get("id"), "box": h.get("box")} for h in plan.get("halls", []) if isinstance(h, dict)]}, open("%s/plan_%s.json" % (out, size), "w"), default=str)
    pickle.dump((size, doc), open("%s/plan_%s.key" % (out, size), "wb"))
    print(size, len(devs), len(plan["ways"]), devs[0], [w["m"] for w in plan["ways"]].__str__()[:300])

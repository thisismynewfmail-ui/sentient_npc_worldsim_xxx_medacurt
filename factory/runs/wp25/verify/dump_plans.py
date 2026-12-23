"""WP-25 verifier: real v2 plan messages (hive_gen2.build_hive2 + HollowManager.plan_msg on a manager holding only the
plan), with the plan's devices and stations (world coords) - written outside the repository.

    PYTHONDONTWRITEBYTECODE=1 python3 -B dump_plans.py <repo> <out_dir> size:seed:rot:doctrine ...
"""
import json, os, sys, time
repo, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, repo)
from sentient.hollow import hive_gen2 as G
from sentient.hollow.manager import HollowManager
from sentient.hollow.stamp import transform

os.makedirs(out, exist_ok=True)
for sp in sys.argv[3:]:
    size, seed, rot, doc = sp.split(":")
    t0 = time.time()
    plan = G.build_hive2(int(seed), doc, size, blocks=False)
    hive = {"id": "hv", "gen": 2, "x": 2000, "y": 72, "z": 3000, "rot": int(rot)}
    to_world, r = transform(hive, plan)
    ex = plan["extent"]
    xs, zs = [], []
    for (lx, lz) in ((ex[0], ex[1]), (ex[2], ex[3]), (ex[0], ex[3]), (ex[2], ex[1])):
        X, _, Z = to_world(lx, 0, lz)
        xs.append(X); zs.append(Z)
    hive["bounds"] = hive["extent"] = [min(xs), min(zs), max(xs), max(zs)]
    M = HollowManager.__new__(HollowManager)
    M.plans = {"hv": plan}
    m = M.plan_msg(hive)
    devs = []
    for d in plan.get("devices") or ():
        X, Y, Z = to_world(*d["a"])
        devs.append({"id": d["id"], "kind": d["kind"], "a": [X, Y, Z], "deck": d.get("deck")})
    sts = []
    for st in plan.get("stations") or ():
        X, Y, Z = to_world(*st["dock"])
        sts.append({"dev": "hv:%s" % st["dev"], "name": st.get("name"), "deck": st.get("deck"), "run": st.get("run"), "dock": [X, Y, Z]})
    path = os.path.join(out, "%s_%s_r%s_%s.json" % (size, seed, rot, doc))
    with open(path, "w") as f:
        json.dump({"plan": m, "devices": devs, "stations": sts, "stairs": plan.get("stairs"), "oy": hive["y"]}, f)
    kinds = {}
    for t in m["runs"]:
        kinds[t["type"]] = kinds.get(t["type"], 0) + 1
    print(path, "%.1fs" % (time.time() - t0), "halls", len(m["halls"]), "runs", len(m["runs"]), kinds, "portals", len(m["portals"]),
          "tanks", len(m["tanks"]), "buds", len(m["buds"]), "stations", len(m["stations"]), "wells", [w["id"] for w in m["wells"]], "decks", m["decks"])

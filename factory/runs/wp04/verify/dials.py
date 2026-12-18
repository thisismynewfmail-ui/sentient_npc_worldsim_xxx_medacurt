import json, sys
sys.path.insert(0, sys.argv[1])
from sentient.hollow import panel_math as P
D = json.load(open(sys.argv[2]))["kinds"]
REN = {("memory", "needles"): "filaments"}
for k in D:
    key = k["key"]
    for p in k.get("params") or []:
        n = REN.get((key, p["p"]), p["p"])
        spec = P.IN[key].get(n)
        hive, lim = float(p["hive"]), float(p["lim"])
        want = (hive, min(hive, lim), max(hive, lim))
        flag = "" if spec == want else "  <-- DIFF"
        # does the load move along the dial?
        lo = P.load(key, {n: lim}); hi = P.load(key, {n: hive})
        print("%-11s %-10s dir=%2s hive=%s lim=%s IN=%s load(hive)=%.3f load(lim)=%.3f%s" % (key, n, p["dir"], hive, lim, spec, hi, lo, flag))
    print("   ", key, "slots", k["slots"], "exp", k.get("exposure"), "| load:", (k.get("load") or "")[:90])

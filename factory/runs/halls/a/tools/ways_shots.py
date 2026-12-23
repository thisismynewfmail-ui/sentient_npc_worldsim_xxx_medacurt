"""ways_shots.py <data.json> <out.json> [way,way]: standing points for the racks overhead: under each loop's one short end, at eye height, looking along it (the first thing a walker sees of it),
and for the rings one place on the ring looking along its curve"""
import json, math, sys
d = json.load(open(sys.argv[1])); P = d["plan"]; only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
D = {x["id"]: x for x in P["decks"]}; out = []
c = next(h for h in P["halls"] if h["id"] == "throat_d2")["box"]; cx, cz = (c[0] + c[3] + 1) / 2, (c[2] + c[5] + 1) / 2
for w in P["ways"]:
    if only and w["id"] not in only: continue
    f = D[w["deck"]]["y0"]; e = f + 1.62
    if w["id"].endswith(".ring"):
        for name, b in (("a", 38), ("b", 236)):
            a, q = math.radians(b), math.radians(b + 34)
            out.append({"name": w["id"].replace(".", "_") + "_" + name, "pos": [cx + 28 * math.cos(a), e, cz + 28 * math.sin(a)], "look": [cx + 27.6 * math.cos(q), f + 3.4, cz + 27.6 * math.sin(q)], "exact": True})
        continue
    # the part of the loop that is in one hall: the hall that holds most of its corners
    pts = [p for p in w["pts"]]
    best = max(P["halls"], key=lambda h: sum(1 for p in pts if h["deck"] == w["deck"] and h["box"][0] <= p[0] <= h["box"][3] + 1 and h["box"][2] <= p[2] <= h["box"][5] + 1))
    b = best["box"]; q = [p for p in pts if b[0] <= p[0] <= b[3] + 1 and b[2] <= p[2] <= b[5] + 1]
    x0, x1, z0, z1 = min(p[0] for p in q), max(p[0] for p in q), min(p[2] for p in q), max(p[2] for p in q); h = w["pts"][0][1] - f
    along = x1 - x0 > z1 - z0; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
    near = [x0 + 0.5, mz + 0.6] if along else [mx + 0.6, z0 + 0.5]; far = [x1, mz] if along else [mx, z1]
    out.append({"name": w["id"].replace(".", "_"), "hall_of": best["id"], "pos": [near[0], e, near[1]], "look": [far[0], f + h * 0.62, far[1]]})
json.dump(out, open(sys.argv[2], "w"), indent=1); print([(s["name"], s.get("hall_of")) for s in out])

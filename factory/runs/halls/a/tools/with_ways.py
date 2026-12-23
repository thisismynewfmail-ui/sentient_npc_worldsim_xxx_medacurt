"""with_ways.py <data.json of dump_hive.py> <fixture_<size>.json of ways1>: puts the fixture's ways (the rails overhead) into the data's plan message, in place
(until the generator lays them itself). The same hive (its rooms are compared), both unturned: the ways are moved, not turned."""
import json, os, sys
src, fix = sys.argv[1:3]
D, X = json.load(open(src)), json.load(open(fix))
P = D["plan"]
def origin(q):
    b = [h for h in q["halls"] if h["kind"] == "throat"][0]["box"]
    return b[0], q["surf"], b[2]
def rooms(q):
    o = origin(q)
    return {h["id"]: [h["box"][i] - o[i % 3] for i in range(6)] for h in q["halls"]}
assert P["rot"] == 0 and X["rot"] == 0, "a turned hive"
a, b = rooms(P), rooms(X)
odd = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
print("rooms: %d here, %d in the fixture, %d differ %s" % (len(a), len(b), len(odd), odd[:6]))
o, f = origin(P), origin(X)
d = [o[i] - f[i] for i in range(3)]
at = lambda p: p and [p[i] + d[i] for i in range(3)] + list(p[3:])
for w in X["ways"]:
    w["pts"], w["wheels"] = [at(p) for p in w["pts"]], [at(p) for p in w.get("wheels") or ()]
    for h in w.get("hatch") or (): h["p"] = at(h["p"])
    for s in w.get("st") or (): s["p"], s["stand"] = at(s.get("p")), at(s.get("stand"))
P["ways"] = X["ways"]
json.dump(D, open(src + ".new", "w"), separators=(",", ":")); os.replace(src + ".new", src)
print("%s: %d ways %s" % (src, len(X["ways"]), [w["id"] for w in X["ways"]]))

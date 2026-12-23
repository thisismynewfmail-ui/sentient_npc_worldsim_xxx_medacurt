"""The judge's data of a hive with a fixture's ways in its plan message (until the generator lays them itself).

    python3 -B with_ways.py <data folder of the judge> <fixture_<size>.json of ways1> <new data folder>

The fixture must be of the same hive (its rooms are compared) and both unturned: the ways are moved, not turned."""
import json, os, sys
src, fix, out = sys.argv[1:4]
meta, F = json.load(open(os.path.join(src, "meta.json"))), json.load(open(fix))
P = meta["plan"]
def origin(q):
    b = [h for h in q["halls"] if h["kind"] == "throat"][0]["box"]
    return b[0], q["surf"], b[2]
def rooms(q):
    o = origin(q)
    return {h["id"]: [h["box"][i] - o[i % 3] for i in range(6)] for h in q["halls"]}
assert P["rot"] == 0 and F["rot"] == 0, "a turned hive"
a, b = rooms(P), rooms(F)
odd = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
print("rooms: %d here, %d in the fixture, %d differ %s" % (len(a), len(b), len(odd), odd[:6]))
o, f = origin(P), origin(F)
d = [o[i] - f[i] for i in range(3)]
at = lambda p: p and [p[i] + d[i] for i in range(3)] + list(p[3:])
for w in F["ways"]:
    w["pts"], w["wheels"] = [at(p) for p in w["pts"]], [at(p) for p in w.get("wheels") or ()]
    for h in w.get("hatch") or ():
        h["p"] = at(h["p"])
    for s in w.get("st") or ():
        s["p"], s["stand"] = at(s.get("p")), at(s.get("stand"))
P["ways"] = F["ways"]
os.makedirs(out, exist_ok=True)
for n in ("chunks.bin", "registry.json", "keep.json"):
    t = os.path.join(out, n)
    if os.path.lexists(t):
        os.remove(t)
    os.symlink(os.path.join(os.path.realpath(src), n), t)
json.dump(meta, open(os.path.join(out, "meta.json.new"), "w"), separators=(",", ":"))
os.replace(os.path.join(out, "meta.json.new"), os.path.join(out, "meta.json"))
print("%s: %d ways" % (out, len(F["ways"])))

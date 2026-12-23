"""Scratch: trim a save to one hive's people (records and index), dropping what the Hollow does not need."""
import json, os, shutil, sys
src, dst, keep_hive = sys.argv[1], sys.argv[2], sys.argv[3]
drop = set(sys.argv[4].split(",")) if len(sys.argv) > 4 and sys.argv[4] else set()
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("npcs"))
for d in drop:
    p = os.path.join(dst, d)
    if os.path.isdir(p):
        shutil.rmtree(p)
    elif os.path.exists(p):
        os.remove(p)
h = json.load(open(os.path.join(src, "hollow.json")))
hv = h["hives"][keep_hive]
ids = set(hv.get("units") or ()) | set(hv.get("captives") or ())
for d in hv["devices"].values():
    ids |= {o for o in d["occ"] if o}
h["hives"] = {keep_hive: hv}
u = h.get("ufos")
if isinstance(u, dict) and isinstance(u.get("ships"), dict):
    u["ships"] = {k: v for k, v in u["ships"].items() if (v or {}).get("hive") == keep_hive}
    for sh in u["ships"].values():
        ids |= set(sh.get("crew") or ())
json.dump(h, open(os.path.join(dst, "hollow.json"), "w"))
idx = json.load(open(os.path.join(src, "npcs", "_index.json")))
pl = json.load(open(os.path.join(src, "player.json")))
os.makedirs(os.path.join(dst, "npcs"))
keep = {k: v for k, v in idx["index"].items() if k in ids}
idx["index"] = keep
json.dump(idx, open(os.path.join(dst, "npcs", "_index.json"), "w"))
for i in keep:
    p = os.path.join(src, "npcs", i + ".json")
    if os.path.exists(p):
        shutil.copy(p, os.path.join(dst, "npcs", i + ".json"))
tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(dst) for f in fs)
print("kept", len(keep), "people; total bytes", tot)

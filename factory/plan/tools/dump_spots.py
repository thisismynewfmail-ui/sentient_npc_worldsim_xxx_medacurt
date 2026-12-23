"""Every kind's real places in one hive of the given tree: dump_spots.py <worktree> <out.json> [size] [seed] [doctrine]
{kind: [[x, y, z, f, room, deck, id], ...]} in the world's coordinates of runs/halls/a/tools/dump_hive.py (hive at 1000, 64, 1000, rot 0)."""
import json, sys
sys.dont_write_bytecode = True
W, OUT = sys.argv[1], sys.argv[2]
size = sys.argv[3] if len(sys.argv) > 3 else "large"; seed = int(sys.argv[4]) if len(sys.argv) > 4 else 4242
doc = sys.argv[5] if len(sys.argv) > 5 else "harvest"
sys.path.insert(0, W)
from sentient.hollow import hive_gen2 as G2, stamp as ST, kindspec as KS
from sentient.world import blocks as B
plan = G2.build_hive2(seed, doc, size)
hive = {"id": "hive1", "gen": 2, "x": 1000, "y": 64, "z": 1000, "rot": 0, "devices": {"hive1:%s" % d["id"]: {} for d in plan["devices"]}, "tanks": [], "size": size, "doctrine": doc}
to_world, r = ST.transform(hive, plan)
out = {}
for d in plan["devices"]:
    p = to_world(*d["a"])
    out.setdefault(d["kind"], []).append([p[0], p[1], p[2], (int(d.get("f", 0)) + r) & 3, d.get("room"), d.get("deck"), d["id"], d.get("built", True)])
json.dump(out, open(OUT, "w"), indent=0)
want = set(B.HOLLOW_DEVICE)
print("devices", len(plan["devices"]), "kinds", len(out), "missing", sorted(want - set(out)))
for k in sorted(out):
    print("%-12s x%d %s" % (k, len(out[k]), " ".join("%s@%s,%s,%s f%d" % (o[4], o[0], o[1], o[2], o[3]) for o in out[k][:3])))

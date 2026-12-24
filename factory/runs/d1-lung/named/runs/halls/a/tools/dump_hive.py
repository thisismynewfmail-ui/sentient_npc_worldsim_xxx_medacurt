"""Dump a hive's real voxels and its plan message without a game server (art explorer A's offline renderer).
    dump_hive.py <worktree> <out dir> [--gen 2|1] [--seed 4242] [--size medium] [--doctrine harvest] [--rot 0] [--y 64]
Writes: chunks.bin (per chunk: int32 cx, cz; uint16 ids[32768]; uint8 meta[32768]; padded to 4), chunks.json (list, tiles), plan.json,
registry.json."""
import json, os, struct, sys, time, types
W, OUT = sys.argv[1], sys.argv[2]
A = {}
a = sys.argv[3:]
for i in range(0, len(a), 2):
    A[a[i][2:]] = a[i + 1]
sys.path.insert(0, W)
from sentient.world import blocks as B
from sentient.world.chunk import Chunk, H
from sentient.hollow import stamp as ST

gen = int(A.get("gen", 2)); seed = int(A.get("seed", 4242)); size = A.get("size", "medium"); doc = A.get("doctrine", "harvest")
rot = int(A.get("rot", 0)); oy = int(A.get("y", 64))
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
hid = "hive1"
if gen == 2:
    from sentient.hollow import hive_gen2 as G2
    plan = G2.build_hive2(seed, doc, size)
    devs = {"%s:%s" % (hid, d["id"]): {} for d in plan["devices"]}
    hive = {"id": hid, "gen": 2, "x": 1000, "y": oy, "z": 1000, "rot": rot, "devices": devs, "tanks": [t["id"] for t in plan.get("tanks") or ()],
            "size": size, "doctrine": doc}
    cw = ST.compile_hive2(hive, plan)
else:
    from sentient.hollow import hive_gen as V1
    plan = V1.build_hive(seed, doc, size)
    hive = {"id": hid, "x": 1000, "y": oy, "z": 1000, "rot": rot, "size": size, "doctrine": doc}
    cw = ST.compile_hive(hive, plan)
print("plan + compile %.1fs, %d chunks" % (time.time() - t0, len(cw)))
STONE, DIRT, GRASS = B.bid("stone"), B.bid("dirt"), B.bid("grass")
xs = [k[0] for k in cw]; zs = [k[1] for k in cw]
keys = [(cx, cz) for cx in range(min(xs) - 1, max(xs) + 2) for cz in range(min(zs) - 1, max(zs) + 2)]
with open(os.path.join(OUT, "world.bin"), "wb") as f:
    for (cx, cz) in keys:
        c = Chunk(cx, cz)
        for col in range(256):
            b = col * H
            for y in range(0, oy - 3): c.ids[b + y] = STONE
            for y in range(oy - 3, oy): c.ids[b + y] = DIRT
            c.ids[b + oy] = GRASS
        e = cw.get((cx, cz))
        if e is not None: ST.apply(c, e)
        p = c.to_client(); f.write(struct.pack("<I", len(p))); f.write(p)
stations = [{"key": k, "label": lab, "prof": prof, "store": store, "color": "#%02x%02x%02x" % tuple(col), "motif": motif}
            for (k, lab, prof, store, col, motif) in B.STATION_DEFS]
msg = None
to_world, r = ST.transform(hive, plan)
if gen == 2:
    from sentient.hollow.manager import HollowManager
    stub = types.SimpleNamespace(plans={hid: plan}, _growth_progress=HollowManager._growth_progress)
    ex = plan.get("extent") or G2.EXTENT_BOX[size]
    p0 = to_world(ex[0], 0, ex[1]); p1 = to_world(ex[2], 0, ex[3])
    hive["extent"] = [min(p0[0], p1[0]), min(p0[2], p1[2]), max(p0[0], p1[0]), max(p0[2], p1[2])]
    msg = HollowManager.plan_msg(stub, hive)
hives = [{"id": hid, "name": "Test", "x": hive["x"], "z": hive["z"], "y": oy, "r": 60, "visited": True, "alive": True, "near": None, "size": size, "doctrine": doc}]
json.dump({"registry": {"blocks": B.client_registry(), "stations": stations}, "plan": msg, "hives": hives, "states": [],
           "hive": {k: v for k, v in hive.items() if k != "devices"}, "rooms": {k: v.get("box") for k, v in (plan.get("rooms") or {}).items() if isinstance(v, dict) and v.get("box")} if gen == 1 else None},
          open(os.path.join(OUT, "data.json"), "w"), default=str)
print("done %.1fs, %d chunks written" % (time.time() - t0, len(keys)))

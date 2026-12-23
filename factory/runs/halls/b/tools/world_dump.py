"""Explorer C's quick world: one hive built by the real generator (its grid with the built devices' parts, its tiles, its plan
message by manager.plan_msg) written as chunk buffers the browser's world.js reads, over a flat land.  No server.

  python3 -B world_dump.py <out dir> [size] [doctrine] [seed] [rot]
Writes world.bin (n x [cx i32, cz i32, len u32, bytes]), data.json (registry, plan message, camera helpers, devices)."""
import json, os, struct, sys, types, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import array
from sentient.world import blocks as B
from sentient.items import clothing as C, items as I
from sentient.hollow import hive_gen2 as G2, stamp, manager as M, devices as D
from sentient.life.npc import make_npc, NPC

out = sys.argv[1]
size = sys.argv[2] if len(sys.argv) > 2 else "medium"
doc = sys.argv[3] if len(sys.argv) > 3 else "harvest"
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 4242
rot = int(sys.argv[5]) if len(sys.argv) > 5 else 0
os.makedirs(out, exist_ok=True)
H = 128
plan = G2.build_hive2(seed, doc, size)
hive = {"id": "h1", "gen": 2, "x": 192, "z": 192, "y": 66, "rot": rot, "size": size, "doctrine": doc, "seed": seed, "name": "Test"}
to_world, r = stamp.transform(hive, plan)
e = plan["extent"]
a, b = to_world(e[0], 0, e[1]), to_world(e[2], 0, e[3])
hive["extent"] = [min(a[0], b[0]), min(a[2], b[2]), max(a[0], b[0]), max(a[2], b[2])]
g = plan["grid"]
ov = G2.overlay(plan, tanks=True)
STONE = B.BY_NAME["stone"]["id"]; GRASS = B.BY_NAME.get("grass", B.BY_NAME.get("grass_block"))["id"]; DIRT = B.BY_NAME["dirt"]["id"]
oy = hive["y"]
chunks = {}
cx0, cx1 = (hive["extent"][0] >> 4) - 3, (hive["extent"][2] >> 4) + 3
cz0, cz1 = (hive["extent"][1] >> 4) - 3, (hive["extent"][3] >> 4) + 3
colI = array.array("H", [STONE] * (oy - 3) + [DIRT] * 3 + [GRASS] + [0] * (H - oy - 1))
baseI = array.array("H")
for _ in range(256):
    baseI.extend(colI)
for cx in range(cx0, cx1 + 1):
    for cz in range(cz0, cz1 + 1):
        chunks[(cx, cz)] = [array.array("H", baseI), bytearray(256 * H), {}]
def cell(X, Y, Z, bid, meta):
    c = chunks[(X >> 4, Z >> 4)]
    i = (((X & 15) << 4) | (Z & 15)) * H + Y
    c[0][i] = bid; c[1][i] = meta & 255
for (x, z), (fill_to, clear_from, top) in plan["columns"].items():
    X, Y0, Z = to_world(x, 0, z)
    for y in range(Y0 + int(clear_from), H):
        cell(X, y, Z, 0, 0)
UN = 0xFFFF
wm = stamp.world_meta
for i in range(g.nx):
    for k in range(g.nz):
        base = (i * g.nz + k) * g.ny
        col = g.ids[base:base + g.ny]
        if col.count(UN) == g.ny:
            continue
        x, z = g.x0 + i, g.z0 + k
        X, _, Z = to_world(x, 0, z)
        for j in range(g.ny):
            v = col[j]
            if v != UN:
                m = g.meta[base + j]
                cell(X, oy + g.y0 + j, Z, v, wm(v, m, rot) if (v and rot) else m)
for (x, y, z), (bid, meta) in ov.items():
    X, Y, Z = to_world(x, y, z)
    cell(X, Y, Z, bid, wm(bid, meta, rot) if rot else meta)
rng = random.Random(7)
women = []
for i, (cult, age) in enumerate([("neo", 24), ("elder", 31), ("hearth", 37), ("neo", 42)]):
    d = make_npc(rng, "g%d" % i, None, None, culture=cult, sex="f", age=age, wealth_tier=2)
    app = NPC(d).appearance()
    women.append({"app": app, "look": D.look_of_app(app), "name": d["name"]})
devs = []
from sentient.hollow import kindspec as KS
for (x, y, z), t in plan["tiles"].items():
    X, Y, Z = to_world(x, y, z)
    t = json.loads(json.dumps(t))
    if t.get("type") == "hdev":
        if not KS.live(t["kind"]) and t["kind"] not in D.KINDS:
            continue
        t["f"] = (int(t["f"]) + rot) & 3
        t["dev"] = "h1:" + t["dev"]
        n = len(t["occ"])
        hv = (x * 7 + y * 13 + z * 5) % 10
        t["occ"] = [("p%d_%d_%d_%d" % (x, y, z, s) if (hv + s) % 10 < 7 else None) for s in range(n)]
        t["lk"] = [(women[(x + z + s) % 4]["look"] if o else None) for s, o in enumerate(t["occ"])]
        t["pw"] = 0.85
        devs.append([t["dev"], t["kind"], [X, Y, Z], t["f"]])
    i = (((X & 15) << 4) | (Z & 15)) * H + Y
    chunks[(X >> 4, Z >> 4)][2][str(i)] = t
stub = types.SimpleNamespace(plans={"h1": plan}, _growth_progress=lambda h: {})
hive["devices"] = {}
msg = M.HollowManager.plan_msg(stub, hive) if hasattr(M, "HollowManager") else M.Hollow.plan_msg(stub, hive)
with open(os.path.join(out, "world.bin"), "wb") as f:
    f.write(struct.pack("<I", len(chunks)))
    for (cx, cz), (ids, meta, tiles) in chunks.items():
        tj = json.dumps(tiles).encode() if tiles else b""
        body = b"SWC1" + struct.pack("<iiII", cx, cz, 1, len(tj)) + ids.tobytes() + bytes(meta) + tj + b"BIOM" + bytes(256)
        f.write(struct.pack("<iiI", cx, cz, len(body))); f.write(body)
L2W = {"o": to_world(0, 0, 0), "x": to_world(1, 0, 0), "z": to_world(0, 0, 1)}
# every placement's keep-outs (built and growth slots), in world cells
def W(b):
    p, q = to_world(b[0], b[1], b[2]), to_world(b[3], b[4], b[5])
    return [min(p[0], q[0]), min(p[1], q[1]), min(p[2], q[2]), max(p[0], q[0]), max(p[1], q[1]), max(p[2], q[2])]
specs = []
for s in G2.specs_of(plan):
    specs.append({"id": s["id"], "kind": s["kind"], "deck": s["deck"], "a": list(to_world(*s["a"])), "f": s["f"], "room": s.get("room"),
                  "fp": W(s["fp"]) if s.get("fp") else None, "stand": list(to_world(*s["stand"])) if s.get("stand") else None,
                  "hub": list(to_world(*[float(v) for v in s["hub"]])) if s.get("hub") else None,
                  "sc": [list(to_world(*c[:3])) for c in s.get("sc") or ()], "path": [list(to_world(*c[:3])) for c in s.get("path") or ()],
                  "parts": [list(to_world(*p[:3])) for p in s["parts"]]})
data = {"blocks": B.client_registry(), "clothes": C.client_templates(), "items": I.client_registry(), "plan": msg, "L2W": L2W, "devs": devs,
        "women": women, "specs": specs, "hive": {k: hive[k] for k in ("id", "x", "y", "z", "rot", "size", "doctrine", "seed", "extent")},
        "consoles": [{"cell": list(to_world(*c["cell"])), "dev": c["dev"], "stand": list(to_world(*c["stand"]))} for c in plan["consoles"]],
        "doors": [{"id": d["id"], "cells": [list(to_world(*c)) for c in d["cells"]], "f": (d["f"] + rot) & 3, "role": d.get("role")} for d in plan["doors"]],
        "chunks": [cx0, cz0, cx1, cz1]}
stations = None
try:
    from sentient.items import recipes as R
except Exception:
    pass
json.dump(data, open(os.path.join(out, "data.json"), "w"))
print("hive", size, doc, seed, "extent", hive["extent"], "chunks", len(chunks), "devices", len(devs), "halls", len(msg["halls"]), "runs", len(msg["runs"]))

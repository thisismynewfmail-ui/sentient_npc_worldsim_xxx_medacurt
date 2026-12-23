"""PE (re-verify, focus 4): the tile v2 as the browser would read it, once the chunk hand-off lands.  For every device of
generator v2 plans (small/medium/large, two doctrines, four turns) and a v1 blueprint: state() is JSON-clean (no NaN or
inf), g.sc has one entry a slot with four finite numbers (devices.js seatOf: sc.length >= 4 && every finite), g.ax three
finite numbers inside the browser's 64 m guard, lk one entry a place (str or null, standins.parseLook's grammar), pw in
[0, 1]; and with the hand-off's hdev_tile (runs/wp13/handoff_chunk_hdev_tile.patch, applied in memory) and TILE_V2 the
chunk payload's copy == the push's tile.  Run from a worktree root."""
import json, math, os, re, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D
from sentient.hollow import stamp as ST
from sentient.hollow import hive_gen as G1
from sentient.hollow import hive_gen2 as G2
from sentient.world import chunk as CH

PARSE = re.compile(r"^a(:[0-9a-f]{6}){2}:[0-3](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):[0-2](:[0-9a-f]{6}):\d{3}:-?[0-3]:\d{1,5}$")


def hdev_tile_patched(t):
    def cp(v):
        return list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v
    try:
        f = int(t.get("f") or 0)
        v = int(t.get("v") or 0)
        pw = float(t.get("pw", 1.0))
    except (TypeError, ValueError):
        f, v, pw = 0, 0, 1.0
    out = {"type": "hdev", "kind": t.get("kind"), "dev": t.get("dev"), "v": v, "f": f, "occ": list(t.get("occ") or []),
           "pw": pw, "st": {k: cp(x) for k, x in dict(t.get("st") or {}).items()},
           "cfg": {k: cp(x) for k, x in dict(t.get("cfg") or {}).items()}}
    if isinstance(t.get("lk"), list):
        out["lk"] = [x if isinstance(x, str) else None for x in t["lk"]]
    if isinstance(t.get("g"), dict):
        out["g"] = {k: cp(x) for k, x in t["g"].items()}
    return out


bad = []
n = 0
kinds_g = {}


def check_dev(tag, H, hive, dev):
    global n
    n += 1
    st = H.devices.state(hive, dev)
    try:
        json.dumps(st, allow_nan=False)
    except ValueError as e:
        bad.append((tag, dev["id"], "not JSON-clean", str(e)))
    g = st["g"]
    sc = g.get("sc")
    slots = int(dev.get("slots", 0))
    if slots and (not isinstance(sc, list) or len(sc) != slots or
                  not all(isinstance(e, list) and len(e) >= 4 and all(isinstance(x, (int, float)) and math.isfinite(x)
                                                                       for x in e) for e in sc)):
        bad.append((tag, dev["id"], "g.sc", sc))
    ax = g.get("ax")
    if ax is not None and not (isinstance(ax, list) and len(ax) >= 3 and all(math.isfinite(x) and abs(x) < 64 for x in ax[:3])):
        bad.append((tag, dev["id"], "g.ax outside the browser's guard", ax))
    if len(st["lk"]) != len(st["occ"]) or any(x is not None and not PARSE.match(x) for x in st["lk"]):
        bad.append((tag, dev["id"], "lk", st["lk"]))
    if not (0.0 <= st["pw"] <= 1.0):
        bad.append((tag, dev["id"], "pw", st["pw"]))
    kinds_g.setdefault(dev["kind"], set()).update(g)
    # the hand-off: payload copy == push tile
    D.TILE_V2 = True
    try:
        t = H.devices.tile(hive, dev)
        if hdev_tile_patched(t) != t:
            bad.append((tag, dev["id"], "payload != push with the hand-off"))
        if CH.hdev_tile(t) == t:
            bad.append((tag, dev["id"], "today's hdev_tile would carry lk/g ?"))
    finally:
        D.TILE_V2 = False


for size in ("small", "medium", "large"):
    for doctrine in ("harvest", "choir"):
        plan = G2.build_hive2(11, doctrine, size, blocks=False)
        for rot in range(4):
            H = HS.stand_h()
            hive = HS._base_record("pe%s%s%d" % (size[0], doctrine[0], rot), 11, doctrine, size, (2000, 60, 2000))
            hive["rot"] = rot
            hive["gen"] = 2
            to_world, r_ = ST.transform(hive, plan)
            for spec in plan["devices"]:
                if spec["kind"] in ("pen", "stand") or spec["kind"] not in D.KINDS:
                    continue
                dev = H.devices.make(hive, spec, to_world, r_)
                hive["devices"][dev["id"]] = dev
                check_dev("v2 %s %s r%d" % (size, doctrine, rot), H, hive, dev)
bp = G1.build_hive(4242, "labor", "large")
for rot in range(4):
    H = HS.stand_h()
    hive = HS._base_record("pe1%d" % rot, 4242, "labor", "large", (3000, 60, 3000))
    hive["rot"] = rot
    to_world, r_ = ST.transform(hive, bp)
    for spec in bp["devices"]:
        if spec["kind"] in ("pen", "stand") or spec["kind"] not in D.KINDS:
            continue
        dev = H.devices.make(hive, spec, to_world, r_)
        hive["devices"][dev["id"]] = dev
        check_dev("v1 large r%d" % rot, H, hive, dev)
for b in bad[:30]:
    print("BAD", b)
print("devices %d; g keys by kind: %s" % (n, {k: sorted(v) for k, v in sorted(kinds_g.items())}))
print("RESULT", "OK" if not bad else "BAD %d" % len(bad))

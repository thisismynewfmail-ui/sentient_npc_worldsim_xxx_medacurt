"""PD (re-verify, focus 3): the wheel's walkers.  On real blueprints - v1 hive_gen (walk3) and generator v2's deck-3
dynamos (walk3) - at every turn of the hive (rot 0..3): Devices.make's body frames and the tile's g.sc name the walker
cells (the blueprint's own `walk` and its k='walker' anchors, moved to the world), facing the device's f; a live woman
put in (Dynamo.body_at with her) stands on the same cell; and dev_basic.Dynamo.body_at's (-0.9, 0, 0.9) along the axle
is used only when the record has no walk cells.  Also: a v1 dynamo record as the M0 save keeps it (walk, body saved).
Prints BAD lines and a summary.  Run from a worktree root."""
import json, math, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D
from sentient.hollow import stamp as ST
from sentient.hollow import hive_gen as G1
from sentient.hollow import hive_gen2 as G2

bad = []
n_dev = n_slot = 0
fallback_used = 0
seen_f = set()


def check_dev(tag, H, hive, spec, to_world, rot, walkers):
    global n_dev, n_slot, fallback_used
    dev = H.devices.make(hive, spec, to_world, rot)
    n_dev += 1
    k = D.KINDS["dynamo"]
    f = dev["f"]
    seen_f.add(f)
    a = dev["a"]
    walk_w = [list(to_world(*c)) for c in spec.get("walk") or ()]
    if not walk_w:
        fallback_used += 1
        bad.append((tag, spec["id"], "no walk cells in the blueprint"))
        return
    if dev.get("walk") != walk_w or not all(isinstance(v, int) for c in dev["walk"] for v in c):
        bad.append((tag, spec["id"], "dev.walk", dev.get("walk"), walk_w))
    # the blueprint's walker anchors for this device, moved to the world
    wa = sorted(tuple(to_world(*w["p"])) for w in walkers if w.get("dev") == spec["id"])
    if wa != sorted(tuple(c) for c in walk_w):
        bad.append((tag, spec["id"], "walker anchors != walk cells", wa, walk_w))
    if int(dev["slots"]) > len(walk_w):
        bad.append((tag, spec["id"], "more slots than walk cells: the fallback places some", dev["slots"], len(walk_w)))
    yaw = D.yaw_of(f)
    g = dev["g"]
    for i in range(int(dev["slots"])):
        n_slot += 1
        c = walk_w[i]
        want_body = [c[0] + 0.5, c[1] + 0.0, c[2] + 0.5]
        b = dev["body"][i]
        if max(abs(b[j] - want_body[j]) for j in range(3)) > 1e-6 or abs(b[3] - round(yaw, 4)) > 1e-6:
            bad.append((tag, spec["id"], i, "body", b, want_body + [yaw]))
        e = g["sc"][i]
        want_sc = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]
        if max(abs(e[j] - want_sc[j]) for j in range(3)) > 1e-3 or abs(e[3] - round(yaw, 4)) > 1e-6:
            bad.append((tag, spec["id"], i, "g.sc", e, want_sc))
        # the cell under the walker's feet in g.sc: floor(anchor + sc) == the walk cell
        cell = [math.floor(a[0] + 0.5 + e[0]), int(round(a[1] + e[1])), math.floor(a[2] + 0.5 + e[2])]
        if cell != c:
            bad.append((tag, spec["id"], i, "g.sc names cell", cell, c))
        # a live woman put in stands there (Dynamo.body_at with her - her height does not matter on the wheel)
        n = type("N", (), {"phen": {"height": 1.92}, "id": "x"})()
        p, yw = k.body_at(dev, i, n)
        if max(abs(p[j] - want_body[j]) for j in range(3)) > 1e-6 or abs(yw - yaw) > 1e-9:
            bad.append((tag, spec["id"], i, "live body_at", p, want_body))
    # the browser's stand-in seat for the wheel (web/js/hollow/standins.js V1_STANDINS.dynamo.seat): slot s at (s - 1) m
    # along DIRS[(f + 3) & 3], 3 m under the axle - does it name the same cell as the server's body?
    for i in range(int(dev["slots"])):
        d = D.DIRS[(f + 3) & 3]
        off = (i % 3) - 1
        cs = [a[0] + 0.5 + d[0] * off, a[1] - 3.0, a[2] + 0.5 + d[1] * off]
        b = dev["body"][i]
        if max(abs(cs[j] - b[j]) for j in range(3)) > 1e-6:
            bad.append((tag, spec["id"], i, "client stand-in seat", cs, b[:3]))
    # the fallback: the record without walk cells
    dev2 = dict(dev)
    dev2.pop("walk", None)
    fb = [k.body_at(dev2, i)[0] for i in range(int(dev["slots"]))]
    gap = max(abs(fb[i][j] - (walk_w[i][j] + (0.5 if j != 1 else 0.0))) for i in range(len(fb)) for j in range(3))
    return dev, gap


gaps = []
# -- v1 blueprints
for size in ("small", "medium", "large"):
    for doctrine in ("harvest", "labor"):
        bp = G1.build_hive(4242, doctrine, size)
        walkers = [w for w in bp["anchors"] if w.get("k") == "walker"]
        specs = [d for d in bp["devices"] if d["kind"] == "dynamo"]
        for rot in range(4):
            H = HS.stand_h()
            hive = HS._base_record("v1%s%s%d" % (size[0], doctrine[0], rot), 4242, doctrine, size, (1000, 60, 1000))
            hive["rot"] = rot
            to_world, r_ = ST.transform(hive, bp)
            for spec in specs:
                out = check_dev("v1 %s %s rot%d" % (size, doctrine, rot), H, hive, spec, to_world, r_, walkers)
                if out:
                    gaps.append(out[1])
        print("v1 %s %s: %d dynamos" % (size, doctrine, len(specs)))
# -- generator v2 plans
for size in ("small", "medium", "large"):
    for doctrine in ("harvest", "labor"):
        plan = G2.build_hive2(7, doctrine, size, blocks=False)
        walkers = [w for w in plan["anchors"] if w.get("k") == "walker"]
        specs = [d for d in plan["devices"] if d["kind"] == "dynamo"]
        for rot in range(4):
            H = HS.stand_h()
            hive = HS._base_record("v2%s%s%d" % (size[0], doctrine[0], rot), 7, doctrine, size, (1000, 60, 1000))
            hive["rot"] = rot
            hive["gen"] = 2
            to_world, r_ = ST.transform(hive, plan)
            for spec in specs:
                out = check_dev("v2 %s %s rot%d" % (size, doctrine, rot), H, hive, spec, to_world, r_, walkers)
                if out:
                    gaps.append(out[1])
        print("v2 %s %s: %d dynamos (spec keys %s)" % (size, doctrine, len(specs), sorted(specs[0]) if specs else None))
# -- the M0 save's dynamo records (as saved)
hj = json.load(open(os.path.join(ROOT, "tests", "data", "save_v1", "hollow.json"), encoding="utf-8"))
for hv in hj["hives"].values():
    for dv in hv["devices"].values():
        if dv["kind"] != "dynamo":
            continue
        H = HS.stand_h()
        g = H.devices.geometry(hv, dv)
        a = dv["a"]
        ok = isinstance(dv.get("walk"), list) and len(dv["walk"]) == int(dv["slots"]) and all(
            [math.floor(a[0] + 0.5 + e[0]), int(round(a[1] + e[1])), math.floor(a[2] + 0.5 + e[2])] == c
            for e, c in zip(g["sc"], dv["walk"]))
        print("M0 save dynamo %s f=%s walk=%s g.sc names the walk cells: %s; g.ax %s" % (dv["id"], dv.get("f"), dv.get("walk"),
                                                                                       ok, g.get("ax")))
        if not ok:
            bad.append(("M0", dv["id"], "saved record's g.sc", g.get("sc"), dv.get("walk")))
for b in bad[:40]:
    print("BAD", b)
print("devices %d, slots %d, facings seen %s, fallback used %d, fallback offset from the walk cells: max %.3f m"
      % (n_dev, n_slot, sorted(seen_f), fallback_used, max(gaps) if gaps else -1))
print("RESULT", "OK" if not bad else "BAD %d" % len(bad))

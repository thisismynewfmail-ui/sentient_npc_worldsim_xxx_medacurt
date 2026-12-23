"""DP2 (my own, focus 4): the deck bank a tile publishes on real v2 hives after the economy closer: every device's pw == its own deck's bank (the surface
reads deck 1's), off = 0; partial and junk eco never break a tile; the consoles map of real v2 plans (every turn) finds its device by its cell."""
import copy, json, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D, economy as E, stamp as ST, hive_gen2 as G2
NAN = float("nan")
bad, n, ncons, ndev, grown = [], 0, 0, 0, 0


def ck(ok, what):
    global n
    n += 1
    if not ok and len(bad) < 40:
        bad.append(what)


for size in ("small", "medium", "large"):
    for doctrine in ("harvest", "labor", "archive", "choir"):
        plan = G2.build_hive2(7, doctrine, size, blocks=False)
        kinds = {}
        for d in plan["devices"]:
            kinds[d["kind"]] = max(kinds.get(d["kind"], 0), int(d.get("slots", 1) or 0))
        made = []
        for k, s in kinds.items():
            if k not in D.KINDS:
                HS.standin_kind(k, slots=s, holds=s > 0, capacity=s > 0, pose=(k if s > 0 else None)); made.append(k)
        try:
            for rot in range(4):
                H = HS.stand_h()
                hive = HS._base_record("v2", 7, doctrine, size, (1000, 100, 1000)); hive["rot"] = rot
                H.hives["v2"] = hive
                E.init_eco(hive, plan)
                tw, r = ST.transform(hive, plan)
                for spec in plan["devices"]:
                    d = H.devices.make(hive, spec, tw, r); hive["devices"][d["id"]] = d
                cons = {}
                for c in plan.get("consoles") or ():
                    w = tw(*c["cell"])
                    cons["%d,%d,%d" % tuple(w)] = "v2:" + c["dev"] if not str(c["dev"]).startswith("v2:") else c["dev"]
                hive["consoles"] = cons
                H.devices.index_hive(hive)
                hive["eco"]["power"]["bank"] = [0.91, 0.42, 0.13]
                for d in hive["devices"].values():
                    ndev += 1
                    want = [0.91, 0.42, 0.13][max(0, min(2, max(1, int(d.get("deck") or 1)) - 1))]
                    t = H.devices.tile(hive, d)
                    ck(abs(t["pw"] - want) < 1e-9, ("pw", size, doctrine, d["kind"], d.get("deck"), t["pw"], want))
                    ck(json.dumps(t, allow_nan=False), "json")
                for key, did in cons.items():
                    if did not in hive["devices"]:
                        grown += 1                       # (a bud's console: its device is not there until it grows)
                        ck(H.devices.at([int(v) for v in key.split(",")])[1] is None, ("a console of no device", key, did))
                        continue
                    ncons += 1
                    h2, d2 = H.devices.at([int(v) for v in key.split(",")])
                    ck(d2 is not None and d2["id"] == did, ("console", key, did, d2 and d2["id"]))
                d = next(iter(hive["devices"].values()))
                keep = hive["eco"]
                for label, eco in (("{}", {}), ("power {}", dict(keep, power={})), ("bank short", dict(keep, power=dict(keep["power"], bank=[0.5]))),
                                   ("bank nan", dict(keep, power=dict(keep["power"], bank=[NAN] * 3))), ("bank None", dict(keep, power=dict(keep["power"], bank=None))),
                                   ("bank 'x'", dict(keep, power=dict(keep["power"], bank="xyz"))), ("eco 5", 5), ("eco None", None)):
                    hive["eco"] = eco
                    for d in list(hive["devices"].values())[:6]:
                        try:
                            t = H.devices.state(hive, d)
                            ck(0.0 <= t["pw"] <= 1.0 and json.dumps(t, allow_nan=False), ("junk eco", label, t["pw"]))
                        except Exception as e:
                            ck(False, ("junk eco RAISES", label, d["kind"], type(e).__name__, str(e)[:80]))
        finally:
            for k in made:
                HS.forget_kind(k)
print("devices %d, consoles %d (and %d of buds not grown), checks %d, bad %d" % (ndev, ncons, grown, n, len(bad)))
for b in bad:
    print("BAD", b)
print("RESULT", "OK" if not bad else "BAD")

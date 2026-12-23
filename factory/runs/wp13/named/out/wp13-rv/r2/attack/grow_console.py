"""GC (my own, a seam): a grown device's console after HollowManager.grow_device - does Devices.at find the device by it before the next load?  Also a
far v2 hive whose record has no consoles: _heal2 fills them after index_hive ran (the _restore_step order)."""
import os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.world import blocks as B
from sentient.hollow import devices as D, economy as E, stamp as ST, hive_gen2 as G2
from sentient.hollow.manager import HollowManager as HM
plan = G2.build_hive2(7, "harvest", "large", blocks=False)
kinds = {}
for d in plan["devices"]:
    kinds[d["kind"]] = max(kinds.get(d["kind"], 0), int(d.get("slots", 1) or 0))
for al in plan.get("alcoves") or ():
    if al.get("spec"):
        kinds[al["spec"]["kind"]] = max(kinds.get(al["spec"]["kind"], 0), int(al["spec"].get("slots", 1) or 0))
for k, s in kinds.items():
    if k not in D.KINDS:
        HS.standin_kind(k, slots=s, holds=s > 0, capacity=s > 0, pose=(k if s > 0 else None))
H = HS.stand_h()
hive = HS._base_record("v2", 7, "harvest", "large", (1000, 100, 1000)); H.hives["v2"] = hive
E.init_eco(hive, plan)
H.plans = {"v2": plan}
tw, rot = ST.transform(hive, plan)
for spec in plan["devices"]:
    d = H.devices.make(hive, spec, tw, rot); hive["devices"][d["id"]] = d
hive["consoles"] = HM._consoles_of(H, hive, plan, tw)
H.devices.index_hive(hive)
print("consoles at the founding", len(hive["consoles"]), "indexed", len(H.devices.by_console))
H._stamp_more = lambda *a, **k: None
H.place_blocks = lambda *a, **k: None
for k_ in ("throatway", "censer"):
    B.HOLLOW_DEVICE.setdefault(k_, B.HOLLOW_DEVICE["frame"])    # (in memory only: the D-wave registers its real block)
want = {c["dev"]: c for c in plan["consoles"]}
n = 0
for al in list(plan.get("alcoves") or ()):
    spec = al.get("spec")
    if spec is None or spec["id"] not in want or B.HOLLOW_DEVICE.get(spec["kind"]) is None:
        continue
    try:
        r = HM.grow_device(H, hive, al["id"], spec["kind"], by="admin")
    except Exception as e:
        r = "%s: %s" % (type(e).__name__, e)
    did = "v2:" + spec["id"]
    cells = [c for c, i in hive["consoles"].items() if i == did]
    for c in cells:
        cell = [int(v) for v in c.split(",")]
        f1 = H.devices.at(cell)[1]
        H.devices.index_hive(hive)
        f2 = H.devices.at(cell)[1]
        n += 1
        print("grown %-24s console %s: found right after the growth %s; after another index_hive %s" % (did, c, f1 and f1["id"], f2 and f2["id"]))
print("grown devices with a console:", n)
# a far hive whose record lacks the map (_restore_step: index_hive at the load, _heal2 when the plan is back)
H2 = HS.stand_h(); h2 = dict(hive); h2.pop("consoles"); H2.hives["v2"] = h2
H2.devices.index_hive(h2)
HM._heal2(type("M", (), {"_consoles_of": lambda s, a, b, c=None: HM._consoles_of(H2, a, b, c)})(), h2, plan)
print("far hive without the map: healed", len(h2["consoles"]), "consoles, indexed", len(H2.devices.by_console))
print([(a.get("id"), a.get("kinds"), (a.get("spec") or {}).get("id"), (a.get("spec") or {}).get("kind")) for a in plan.get("alcoves") or ()][:30])
print([c for c in plan["consoles"] if str(c["dev"]).startswith("grow")][:4])
print({k: B.HOLLOW_DEVICE.get(k) for k in ("throatway", "censer", "lung", "carillon")})

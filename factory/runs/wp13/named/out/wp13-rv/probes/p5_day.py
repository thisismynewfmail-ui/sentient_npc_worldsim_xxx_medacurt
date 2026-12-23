"""One game day out of the world on a stand-in v1 hive (every v1 holding kind, 22 women held or penned), the manager's
own v1 beat (_hive_beat: power, reach, the devices at work, the Cantor's decisions every CANTOR_EVERY) - run at the
base and at the head with the same seeds; the end state minus the keys framework v2 adds is printed as JSON."""
import json, random, sys
sys.dont_write_bytecode = True
root = sys.argv[1]
sys.path.insert(0, root); sys.path.insert(0, root + "/tests")
import hollowstand as HS
from sentient.hollow import devices as D
random.seed(1234)
H = HS.stand_h()
from sentient.hollow.manager import HollowManager
type(H)._hive_beat = HollowManager._hive_beat          # (the manager's own v1 beat, on the stand-in)
for attr, val in (("_cantor", {}), ("_gal", {})):
    if not hasattr(H, attr):
        setattr(H, attr, val)
from sentient.core import errors as ERR
_seen = []
_orig_report = ERR.report
def _rep(where="", who=None, out=None):
    import traceback
    _seen.append((where, traceback.format_exc().strip().splitlines()[-1]))
ERR.report = _rep
hive = HS.v1_hive(H, hid="d1", doctrine=sys.argv[2] if len(sys.argv) > 2 else "harvest", power=0.97, lumen=6)
i = 0
for kind, n in (("berth", 5), ("frame", 3), ("cocoon", 2), ("loom", 2), ("memory", 2), ("cradle", 3), ("organ", 2),
                ("dynamo", 1), ("echo", 1), ("maw", 1), ("vine", 1)):
    for _ in range(n):
        i += 1
        HS.device(H, hive, kind, i=i, a=[3 * i, 46, 3 * (i % 5)])
hive["pens"].append({"id": "d1:pen0", "cells": [[c, 46, 40] for c in range(3)], "occ": []})
H.devices.index_hive(hive)
ids = HS.fill(H, hive, 22, seed=99)
for nid in ids:
    if nid not in hive["captives"]:
        hive["captives"].append(nid)
# every woman's med worn a little (some exits come due during the day)
rng = random.Random(5)
for nid in ids:
    sm = H.s.npcs.index[nid]
    med = sm.setdefault("med", {})
    med.update({"plasma": round(rng.uniform(0, 0.6), 3), "strain": round(rng.uniform(0, 0.9), 3),
                "hoarse": round(rng.uniform(0, 0.9), 3), "bone": round(rng.uniform(0.7, 1.0), 3), "hush": round(rng.uniform(0, 0.6), 3)})
    rec = H.s.npcs.records[nid]
    rec["med"] = dict(med)
errs = []
now = H.now()
for step in range(48):                                # 48 x 25 clock s = 1200 s = one game day
    H.s.clock.t += 25.0
    try:
        H._hive_beat(hive, 25.0, H.now(), False)
    except Exception as e:
        errs.append(repr(e))
NEW_DEV = ("looks", "g", "proc", "p", "locks", "sab")
out = {"errs": errs[:3], "reported": sorted(set(map(str, _seen)))[:6],
       "hive": {k: hive.get(k) for k in ("power", "lumen", "reach", "orders", "pens", "captives", "stats")},
       "devs": {d["id"]: {k: v for k, v in d.items() if k not in NEW_DEV and k != "t"} for d in hive["devices"].values()},
       "index": {nid: {k: v for k, v in sm.items() if k != "hl"} for nid, sm in H.s.npcs.index.items()},
       "records": {nid: r for nid, r in H.s.npcs.records.items()},
       "log": [e.get("text") for e in getattr(H, "events", [])][-80:]}
print(json.dumps(out, sort_keys=True, default=str))

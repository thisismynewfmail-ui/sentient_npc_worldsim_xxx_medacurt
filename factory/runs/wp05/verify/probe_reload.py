"""Probe: a save and reload mid-session - the v2 record through JSON (allow_nan off), then the beat goes on."""
import os, sys, json
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import economy as ECO, beat2
from sentient.core import errors
H = HS.stand_h()
hive = HS.v2_hive(H)
HS.fill(H, hive, 25, seed=4)
nerr = len(errors._seen)
devs = sorted(hive["devices"].values(), key=lambda d: d["id"])
loom = [d for d in devs if d["kind"] == "loom"][0]
dyn = [d for d in devs if d["kind"] == "dynamo"][0]
HS.run(H, hive, 300, dt=20)
ECO.sabotage(H, hive, dyn, "jam", "p", H.now())
ECO.sabotage(H, hive, loom, "lockout:2", "p", H.now())
ECO.sabotage(H, hive, loom, "stale:alloc", "p", H.now())
hive["eco"]["power"]["bank"][0] = 0.04
HS.run(H, hive, 120, dt=20)
before = ECO.view(hive)
s = json.dumps(hive, allow_nan=False, sort_keys=True)
hive2 = json.loads(s)
H.hives[hive["id"]] = hive2
H.devices.index_hive(hive2)
hive = hive2
HS.run(H, hive, 600, dt=20)
after = ECO.view(hive)
print("JSON ok (%d bytes of eco)" % len(json.dumps(hive["eco"])))
print("tags before", sorted(before["tags"]), "after", sorted(after["tags"]))
print("bands before", before["band"], "after", after["band"], "failed", after["failed"])
print("errors during the run:", list(errors._seen)[nerr:][:5])
try:
    json.dumps(hive, allow_nan=False); print("still plain JSON after the reload and 600 s")
except Exception as e:
    print("NOT JSON:", e)

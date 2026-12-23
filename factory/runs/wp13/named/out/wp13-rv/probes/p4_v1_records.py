"""Dump the device records Devices.make makes for v1 blueprints (hive_gen.build_hive) at four turns, minus the keys the
framework v2 adds (proc p locks sab looks g) - run at the base and at the head, compare."""
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, sys.argv[1] + "/tests")
import hollowstand as HS
from sentient.hollow import hive_gen as HG, stamp as ST, devices as D
out = {}
NEW = ("proc", "p", "locks", "sab", "looks", "g")
for seed, doc, size in ((3, "harvest", "small"), (11, "labor", "medium"), (29, "choir", "large"), (5, "archive", "medium"),
                        (8, "transport", "small")):
    plan = HG.build_hive(seed, doc, size)
    for rot in range(4):
        H = HS.stand_h()
        hive = HS._base_record("v%d" % rot, seed, doc, size, (5000, 70, 5000))
        hive["rot"] = rot
        to_world, r_ = ST.transform(hive, plan)
        for spec in plan["devices"]:
            if spec["kind"] in ("pen", "stand") or spec["kind"] not in D.KINDS:
                continue
            dev = H.devices.make(hive, spec, to_world, r_)
            dev.pop("t", None)
            key = "%d/%s/%s/%d/%s" % (seed, doc, size, rot, dev["id"])
            out[key] = {k: v for k, v in dev.items() if k not in NEW}
            out[key]["_tile"] = H.devices.tile(hive, dev)
print(json.dumps(out, sort_keys=True))

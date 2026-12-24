"""Probe 2: the v1 dynamo's real seats (a hive_gen blueprint through Devices.make, every rotation) against the
browser's tile-less stand-in seat (standins.js V1_STANDINS.dynamo.seat). Writes the server rows to argv[1] as JSON."""
import json, sys
sys.path.insert(0, ".")
from sentient.hollow import devices as D, hive_gen
from sentient.build.blueprint import rotate_xz
D.load_kinds()
rows = []
for size in ("large", "medium"):
    plan = hive_gen.build_hive(7, "harvest", size)
    w, d = plan["w"], plan["d"]
    for rot in range(4):
        def to_world(x, y, z, rot=rot):
            rx, rz = rotate_xz(x, z, w, d, rot)
            return 1000 + rx, 40 + y, 2000 + rz
        class Fake:
            def _now(self):
                return 0.0
        for spec in plan["devices"]:
            if spec.get("kind") != "dynamo":
                continue
            dev = D.Devices.make(Fake(), {"id": "h"}, spec, to_world, rot)
            for slot, b in enumerate(dev["body"]):
                rows.append({"size": size, "rot": rot, "a": dev["a"], "f": dev["f"], "slot": slot, "body": b, "walk": "walk" in dev})
json.dump(rows, open(sys.argv[1], "w"))
print(len(rows), "dynamo seats; walk cells on every one:", all(r["walk"] for r in rows))

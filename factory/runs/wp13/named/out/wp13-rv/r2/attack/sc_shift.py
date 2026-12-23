"""SS (my own): a partial body frame on a device of several places - what g.sc then names (geometry skips the frame)."""
import copy, json, os, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.hollow import devices as D, stamp as ST, hive_gen as G1
H = HS.stand_h()
plan = G1.build_hive(4242, "labor", "medium")
hive = HS._base_record("ss", 7, "labor", "medium", (1000, 100, 1000))
to_world, rot = ST.transform(hive, plan)
spec = [d for d in plan["devices"] if d["kind"] == "dynamo"][0]
dev = H.devices.make(hive, spec, to_world, rot)
print("whole  body", dev["body"], "\n       sc  ", H.devices.geometry(hive, dev)["sc"])
for what, frame in (("None", None), ("short", dev["body"][0][:2]), ("nan", [float("nan")] + dev["body"][0][1:])):
    d = copy.deepcopy(dev); d.pop("g", None); d["body"][0] = frame
    g = H.devices.geometry(hive, d)
    print("%-6s sc  " % what, g["sc"], "ax", g.get("ax"), "| slots", len(d["occ"]), "entries", len(g["sc"]))
for what, frame in (("[None,..]", [None] + dev["body"][0][1:]), ("['x',..]", ["x"] + dev["body"][0][1:])):
    d = copy.deepcopy(dev); d.pop("g", None); d["body"][0] = frame
    try:
        print(what, H.devices.geometry(hive, d)["sc"])
    except Exception as e:
        print(what, "RAISES", type(e).__name__, e)
# a saved g keeps the static geometry: does a saved, partial g pass?
for g in ({}, {"sc": 5}, {"sc": [[1, 2]]}, {"sc": "x"}):
    d = copy.deepcopy(dev); d["g"] = g
    print("saved g", g, "->", H.devices.state(hive, d)["g"])

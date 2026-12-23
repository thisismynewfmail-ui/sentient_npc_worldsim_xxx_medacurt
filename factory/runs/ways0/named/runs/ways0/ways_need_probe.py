"""The real chain, in a tree that has ways.py: a way of a stand-in hive jams, growth's sampler remembers it, the Shunt's score follows.
    ways_need_probe.py <tree>"""
import os, sys
T = sys.argv[1]
sys.path[:0] = [T, os.path.join(T, "tests")]
sys.dont_write_bytecode = True
os.chdir(T)
import hollowstand as HS
from sentient.hollow import growth as G, economy as ECO, kindspec as K, ways as WAYS, hive_gen2 as G2
import json
plan = None
if "--built" in sys.argv:
    full = G2.build_hive2(7, "labor", "small")
    plan = HS.trim_plan(full)
    plan["ways"] = json.loads(json.dumps(full.get("ways") or []))       # (hollowstand.PLAN_KEYS leaves the ways out)
H = HS.stand_h()
hive = HS.v2_hive(H, plan=plan, kinds=HS.first_kinds())
H.plans = {hive["id"]: plan if plan is not None else HS.load_plan()}
net = WAYS.bind(H, hive)
print("net:", None if net is None else sorted(net.ways))
if net is not None:
    st = WAYS._state(hive)
    print("state:", {k: r["st"] for k, r in list(st["w"].items())[:12]}, "need", WAYS.need(hive), "economy.needs has ways:", "ways" in ECO.needs(H, hive))
    row = K.SPECS["shunt"]
    try:
        K.SPECS["shunt"] = dict(row, live=True)
        for k, r in list(st["w"].items())[:2]:
            r["st"] = "jam"
        G._g(hive)
        G._sample_needs(H, hive, H.now())
        print("jammed: ways.need", WAYS.need(hive), "| growth remembers", G._g(hive)["need"].get("ways"), "| the Shunt's score", G._score(hive, "shunt", 1))
    finally:
        K.SPECS["shunt"] = row

"""Does a v2 hive's low sap make its sap seal-doors slack?  (stand-in hive, no world; run from a worktree's root)
Expected by ECONOMY 2.2 / integration row `hive["doors"][id]` runtime {slack, forced}: below 0.25 yes."""
import os, sys
ROOT = os.getcwd()
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]
import hollowstand as HS
from sentient.hollow import economy as ECO

plan = HS.load_plan()
print("plan keys with doors:", [k for k in plan if "door" in k], "doors:", len(plan.get("doors") or ()))
H = HS.stand_h()
hive = HS.v2_hive(H, plan)
doors = []
for d in plan.get("doors") or ():
    e = dict(d)
    e["cells"] = [[c[0], c[1] + 60, c[2]] for c in d.get("cells") or () if c]
    doors.append(e)
hive["a"]["doors"] = doors
sap_doors = [d["id"] for d in doors if d.get("sap")]
print("sap doors:", len(sap_doors), sap_doors[:4])
print("sap modelled (a live galley needed for the line to be kept):", ECO._modelled(hive, "sap"))
hive["eco"].setdefault("line", {})["sap"] = 0.1
HS.run(H, hive, 600.0)
print("sap level after 600 s:", ECO.level(hive, "sap"), "| fallbacks:", (hive["eco"].get("fallback") or hive["eco"].get("fb")))
st = hive.get("doors") or {}
print("hive['doors'] entries:", len(st), "| slack:", sorted(k for k, v in st.items() if isinstance(v, dict) and v.get("slack")))

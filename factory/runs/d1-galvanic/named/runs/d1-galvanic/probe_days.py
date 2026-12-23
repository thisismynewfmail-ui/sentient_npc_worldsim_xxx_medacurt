import sys,os; sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import test_hollow_ground as G, collections, inspect
from sentient.hollow import economy as ECO
src=inspect.getsource(G.alone)
ns=G.__dict__
import re
src=src.replace("def alone(","def alone2(")
# observe at each look
i=src.index("for i in range(int(days * 12)):")
ns["LOOK"]=lambda H,hive: print({k:v for k,v in sorted(collections.Counter(d["kind"] for d in ECO.devices_of(hive) for o in (d.get("occ") or ()) if o).items())}, "bank",[round(x,2) for x in (hive["eco"].get("power",{}) or {}).get("L",[])] or {k:v for k,v in hive["eco"].items() if "bank" in k or k=="power"}, "gal",[(d["st"].get("cur"),d["st"].get("on"),d["st"].get("q")) for d in ECO.devices_of(hive,"galvanic")][:3])
print(src)

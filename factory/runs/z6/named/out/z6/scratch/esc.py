import sys; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
from sentient.hollow import hive_gen2 as G2
for v in (0,14):
    p=G2.build_hive2(823143615,"harvest","large",variant=v)
    print(v,{k:p[k] for k in p if k in ("gate_in","gate_out","ramp_top","masks","pad")}, [ (d["id"],d["role"],d["cells"][0]) for d in p["doors"]])

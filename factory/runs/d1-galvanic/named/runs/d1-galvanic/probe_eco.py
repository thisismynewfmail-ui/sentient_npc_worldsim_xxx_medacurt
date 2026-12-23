import sys,os; sys.dont_write_bytecode=True
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import kinds as K, test_hollow_kind as T
from kinds import ECO
import types
r=T.Run("galvanic",5) 
bed=T.full_of_fit(r,"rates")
from sentient.hollow import dev_galvanic as G
for t in range(4):
    ln=G.Line(bed.hive,bed.dev,(ECO.occ_of(bed.H,bed.dev) or {}).get(bed.dev["id"]))
    print(t,ln.up,ln.kinds,[round(q,2) for q in ln.q],ln.factor(),ln.output(),ECO.power_of(bed.H,bed.hive,bed.dev),bed.dev.get("sat"),bed.dev.get("mx"),[ (m.get("strain"),m.get("grade")) for m in ln.med][:2])
    bed.run(10.0)
print(T.FIT)

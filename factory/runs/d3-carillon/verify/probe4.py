import sys, os, json, time
ROOT=os.environ.get("TREE"); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT+"/tests")
import kinds as K
from sentient.hollow import dev_carillon as DC
for nm in (None,"Persephone Hollingsworth-Vane"):
    bed=K.Ctx("carillon",3).bed(others=("loom",))
    for i in range(60):
        x=bed.woman("calm"); x.med.update(hush=.9,calls={p:.9 for p in DC.CALLING})
    if nm: bed.H.name_of=lambda nid: nm
    for t in ("machine","hive","tamper"):
        m=bed.panel(tab=t).msg; print(nm,t,len(json.dumps(m)),"compact",len(json.dumps(m,separators=(",",":"))))
    p=bed.panel(tab="hive")
    if nm is None: print(json.dumps(bed.k.vals(bed.H,bed.hive,bed.dev,None,None,None)["cond"][:2]))

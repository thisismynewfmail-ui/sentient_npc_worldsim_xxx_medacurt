import sys, os, json
ROOT=os.environ.get("TREE"); sys.path.insert(0, ROOT); sys.path.insert(0, ROOT+"/tests")
import kinds as K
from sentient.hollow import dev_carillon as DC, economy as ECO
def v(b): return b.k.vals(b.H,b.hive,b.dev,None,None,None)
bed=K.Ctx("carillon",3).bed(others=("loom",))
for i in range(5):
    x=bed.woman("calm"); x.med.update(hush=.9,calls={p:.9 for p in DC.CALLING}); x.set(fear=0.0)
a=v(bed); print("before the round:", {k:a[k] for k in("nx_pat","nx_when","nx_n")})
r=DC.next_round(bed.hive,bed.now); bed.far(r[0]-bed.now+25)
b=v(bed); print("after it rang:", {k:b[k] for k in("la_pat","la_n","n_called")}, "orders", bed.hive.get("orders"))
rows=[]
for r0 in DC.rows_of(bed.hive)["work"],DC.rows_of(bed.hive)["sleep"],DC.rows_of(bed.hive)["arches"]:
    for q in range(64):
        g=[bool(q>>j&1) for j in range(6)]
        if sum(g)==3 and g not in rows and sum(x!=y for x,y in zip(g,r0))>=2: rows.append(g); break
print("scramble",bed.act("pins",arg=rows)); c=v(bed); print("scrambled:", {k:c[k] for k in("nx_pat","nx_when","nx_n","word")}, "how", c["day"][0]["how"], "cond", c["cond"][0]["go"], "train.walk", c["train"]["e"]["walk"], c["train"]["e"]["teach"])

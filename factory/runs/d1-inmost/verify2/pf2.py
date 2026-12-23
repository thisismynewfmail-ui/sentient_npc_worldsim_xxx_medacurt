import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K
from sentient.hollow import cantor as C
for bl in (0.385,0.40,0.42,0.44):
  for arr in (0,1):
    bed=K.Ctx("inmost",5).bed(mind=False,others=("berth","cradle","orchard")); h=bed.put("rested"); bed.run(100)
    a0=bed.hive["alarm"]
    if arr: C._cs(bed.hive)["heart"].setdefault(bed.dev["id"],{})["released"]=round(bed.now,1)
    for _ in range(10):
        h.set(blood_loss=bl); bed.run(1)
        if not any(bed.dev["occ"]): break
    print(bl,"order",arr,"now in",(h.n.d.get("ahold") or {}).get("kind"),[m["what"] for m in bed.fx("hollow_heart")],"stumble",bed.eco.get("stumble_t"),"flow target",C.heart_flow(bed.hive,bed.dev,bed.now))

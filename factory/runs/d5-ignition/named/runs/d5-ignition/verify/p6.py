import sys,os,json
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P
def ctx(s=777): return K.Ctx("ignition",s)
print("== I-MS: any verb sequence vs strain/field/session")
import itertools,random
base=None
for seed in range(12):
    r=random.Random(seed); b=ctx().bed(mind=False); hs=b.fill("calm"); b.unit("wright"); b.run(10); e0=[h.ah["end_t"] for h in hs]
    did=[]
    for i in range(12):
        of=[x for x in b.offers(r.randrange(4)) if x[0] not in("free","override")]
        if of: v,s=r.choice(of); did.append((v,b.act(v,slot=s).ok))
        b.run(5)
    print(seed,[d[0] for d in did if d[1]],"strain",[round(h.med["strain"],4) for h in hs],"end moved",[ (h.ah or {}).get("end_t")!=e for h,e in zip(hs,e0)])
print("== shed: her field with power gone while belt number")
for band in ("full","dim","shed","release","failed"):
    b=ctx().bed(mind=False); h=b.put("calm",slot=0); b.free("charge"); b.eco["line"]["charge"]=.3; b.band(band); b.run(20)
    v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm) if h.held else None
    print(band,h.held, v and {k:v[k] for k in("belt","field","gword","off")}, "strain",round(h.med.get("strain",0),4),"ch",round(b.line("charge"),4),"units",b.k.eco_units(b.hive,b.dev,"charge",ECO.occ_of(b.H,b.dev).get(b.dev["id"]) or []))
print("== torque .2")
b=ctx().bed(mind=False); h=b.put("calm",slot=0); b.line("torque",.2); b.run(20); v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); print({k:v[k] for k in("belt","field","gword","off")},h.med.get("strain"))
print("== hot: feels & panel, exits")
b=ctx().bed(mind=False); h=b.put("calm",slot=0); h.set(anger=0)
b.pins[h.nid]={"hr":150}; b.run(10); print(h.ah.get("hot"),h.ah.get("over"),b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["gword"])
b.pins.clear(); h.body.hr=80; b.run(5); b.pins[h.nid]={"hr":150}; b.run(3); print("hot",h.ah.get("hot"),"over",h.ah.get("over"))
print("== v1 hive")
try:
    b=ctx().bed(mind=False,gen=1); h=b.put("calm",slot=0); b.run(20); print("v1 ok",b.dev["st"])
except Exception as e: print("v1",type(e).__name__,e)

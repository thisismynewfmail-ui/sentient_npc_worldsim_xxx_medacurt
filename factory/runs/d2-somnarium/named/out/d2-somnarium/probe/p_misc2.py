from common import *
c=ctx(7); bed=c.bed(); h=bed.put("rested"); now=bed.now; nxt=A.shift_start(A.shift_n(now)+1)
bed.run(nxt-now+5); print("stage",bed.dev["st"]["stage"],set(h.events)); 
print("log:",[ (l.get("k"),l) if isinstance(l,dict) else l for l in (bed.dev.get("log") or getattr(bed.D,"logs",{}).get(bed.dev["id"]) or [])][-4:], [k for k in bed.dev])
p=bed.panel(0); print([ (k,v) for k,v in p.vals.items() if "log" in k][:3])
for bl in (0.3,0.33,0.36):
    c=ctx(6); bed=c.bed(others=("cradle","vine")); h=bed.put("rested"); h.set(blood_loss=bl); bed.run(3)
    print(bl,"lvl",D.vital_level(h.body),"held in",h.dev["kind"] if h.dev else None,"ease",h.ah.get("ease") if h.ah else None,"failing",D.failing(bed.H,h.nid),"orders",bed.hive.get("orders"))

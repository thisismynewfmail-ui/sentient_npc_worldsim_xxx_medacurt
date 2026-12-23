from h import *
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); h.set(blood_loss=0.37)
for i in range(3): b.run(1.0); v=b.k.vals(b.H,b.hive,b.dev,0,h.n,None); print(i+1,"ease",h.ah.get("ease"),"gauge",v["ml_h"],v["wait"],"sp",b.dev["st"]["sp"])

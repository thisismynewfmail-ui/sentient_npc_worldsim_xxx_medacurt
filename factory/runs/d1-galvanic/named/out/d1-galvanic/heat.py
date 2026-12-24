import sys,os
sys.path[:0]=[os.getcwd(),"tests"]
import tests.kinds as K
from sentient.hollow import economy as ECO
c=K.Ctx("galvanic",seed=5); b=c.bed(mind=False); w=b.fill("rested")
for x in w: x.pin(strain=0.0,energy=0.95)
u=b.k.eco_units; acc=[]
def spy(h,d,res,o):
    v=u(h,d,res,o); acc.append((res,round(b.now,1),v,len(o))); return v
b.k.eco_units=spy
b.run(50); 
for r in ("heat","salt"): print(r,[a for a in acc if a[0]==r and a[2]!=1.0][:9], len([a for a in acc if a[0]==r]))
print(b.used("salt"), b.made("heat"), b.made("power"))
acc.clear(); b.run(37*50,scale=10.0); h=[a for a in acc if a[0]=="heat"]; print("37 h:",len(h),"beats, mean",sum(a[2] for a in h)/len(h),"first off",[a for a in h if a[2]!=1.0][:3], "end_t",[x.held for x in w], "kl",b.dev["proc"]["kl"])

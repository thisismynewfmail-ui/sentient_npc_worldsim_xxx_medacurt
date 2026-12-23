import sys,os,random,json
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from collections import Counter
from sentient.hollow import dev_galvanic as G, economy as ECO, kindspec as KS
from sentient.core import errors
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
def pw(b): return round(ECO.power_of(b.H,b.hive,b.dev),4)
# A all eight real minds, several angry: refusals natural length, own drop events
print("A two and eight real refusers")
for angry in ((5,),(2,5),tuple(range(8))):
    sp=[];own=0;notes=0;dark=0;sec=0;sayself=0;ev=Counter()
    for seed in range(4):
        c=Ctx("galvanic",seed=seed+50); b=c.bed(mind=True); random.seed(seed); w=b.fill("rested"); cur=None;n=0
        for t in range(400):
            for i in angry: w[i].set(anger=1.0,rebellious=1.0,fear=0.0)
            pre={i:len(w[i].events) for i in range(8)}
            b.run(1); sec+=1; dark+= pw(b)==0
            op=b.dev["proc"].get("opener")
            for i in range(8):
                for e in w[i].events[pre[i]:]:
                    ev[e]+=1
                    if e=="drop" and G.opener(w[i].ah): own+=1
            if op!=cur:
                if cur: sp.append(n)
                cur=op;n=0
            n+=1
        for i in angry: notes+=((b.hive.get("notes") or {}).get(w[i].nid) or {}).get("open",0)
    sp.sort(); print(angry,"spells",len(sp),"median",sp[len(sp)//2] if sp else None,"ones",sp.count(1),"dark share %.2f"%(dark/sec),"own drop",own,"notes",notes,dict(ev))
# B save/restore with a debt
print("B debt through json, and re-seat")
c=Ctx("galvanic",seed=3); b=c.bed(mind=False); w=b.fill("rested")
for x in w: x.set(energy=0.95)
b.leave(w[2]); b.far(400,steps=5); print("away",b.dev["proc"]["s"][2]["away_h"]); b.let_out(w[2],"freed"); print("owed",b.dev["proc"].get("owed"))
b.dev["proc"]=json.loads(json.dumps(b.dev["proc"])); 
for bad in ({"owed":[1]},{"owed":{"x":"y"}},{"owed":{"x":[float("nan"),1]}},{"owed":{5:None}},{"dry":"q"},{"seeded":"yes"}):
    d=dict(b.dev["proc"]); b2=c.bed(mind=False); b2.fill("rested"); b2.dev["proc"].update(json.loads(json.dumps(bad))); b2.run(3); print("junk",bad,"->",b2.dev["proc"].get("owed"),pw(b2))
b.come(w[2]); e=w[2].body.energy; b.run(1); print("paid",round(e-w[2].body.energy,3),"owed",b.dev["proc"].get("owed"))
# water flicker
print("C water hysteresis"); b=c.bed(mind=False); w=b.fill("rested"); 
for v in (1,.2,.06,.04,.06,.2,.29,.31,.2):
    b.dev["sat"]={"water":v}; b.k.work(b.H,b.hive,b.dev,1.0,b.now); print(v,pw(b),b.dev["st"]["open"],b.dev["proc"]["dry"],end=" | ")
print("\nerrors",[str(x)[:200] for x in (getattr(errors,"_seen",None) or getattr(errors,"SEEN",None) or [])][:5])

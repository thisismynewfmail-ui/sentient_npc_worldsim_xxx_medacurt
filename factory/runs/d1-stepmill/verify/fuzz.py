"""Random player hands, comings and goings, hive work: invariants on every step (new seeds)."""
import os,sys
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"probe1.py")).read().split('@sec("1 ')[0]
exec(src)
import random
from collections import Counter
bad=Counter(); ex={}; did=Counter()
def note(k,d):
    bad[k]+=1; ex.setdefault(k,d)
n0=dict(errors.counts()) if callable(getattr(errors,"counts",None)) else {}
for sd in range(int(sys.argv[2]),int(sys.argv[3])):
    seed=sd; c=K.Ctx("stepmill",sd); R=random.Random(sd); b=c.bed(mind=R.random()<.3,others=K.CARE).equip(); hs=[]
    trail=[]
    for i in range(6):
        if R.random()<.7: hs.append(b.put("rested",slot=i,out=R.random()<.3))
    stopped={}
    for st in range(40):
        a=R.random()
        ends={h.nid:(h.ah or {}).get("end_t") for h in hs if h.held and h.n}
        try:
            if a<.45:
                v,s=R.choice([("stopstall",1),("crown",1),("free",1),("salve",1),("jam",0),("cover",0),("slip",0),("cams",0),("bolts",0),("cell",0),("guide",0)])
                sl=R.randrange(6) if s else None
                tolls={i:b.k.climb(b.dev,i,(h.ah if h.n else None)) for h in hs if h.held for i in [h.slot]}
                g=b.act(v,slot=sl); did[(v,g.ok)]+=1; trail.append((v,sl,g.ok))
                for h in hs:
                    if h.held and h.slot in tolls and b.k.climb(b.dev,h.slot,(h.ah if h.n else None))>tolls[h.slot]+1e-9: note("verb raised climb",(sd,st,v,sl))
                if v=="stopstall" and g.ok: stopped[sl]=b.now
            elif a<.6 and hs:
                h=R.choice(hs)
                if h.held: (b.leave if h.n else b.come)(h); trail.append(("move",h.slot))
            elif a<.7:
                j=R.choice(["unjam","restart"]); r=b.do(j) if j in b.open_chores() else None; trail.append((j,r))
                if j=="restart" and r:
                    for s,t in stopped.items():
                        if b.now-t<25-1 and b.k.look(b.dev,s)["still"] is None and b.dev["occ"][s]: note("stall restarted under half an hour after a hand stopped it",(sd,st,s,b.now-t))
            else: b.run(R.choice([1,5,20,60]),scale=R.choice([1,10,60])); trail.append("run")
        except Exception as e:
            note("raise "+type(e).__name__+str(e)[:80],(sd,st,trail[-3:],traceback.format_exc()[-300:]))
        for i,nid in enumerate(b.dev["occ"]):
            if not nid: continue
            h=b.women[nid]; p=b.k.look(b.dev,i)
            if not p["crown"] and b.k.climb(b.dev,i,(h.ah if h.n else None))>0: note("driven with crown off",(sd,st,i,"in" if h.n else "out",trail[-6:]))
            m=h.med.get("strain",0)
            if not 0<=m<=.6+1e-6: note("strain range",(sd,m))
            if h.n and not h.n.alive: note("dead",sd)
            if h.n and ends.get(nid) and (h.ah or {}).get("end_t") and h.ah["end_t"]>ends[nid]+1e-6: note("end_t later",(sd,st,trail[-2:]))
        s=b.dev["st"]
        if not 0<=s["w"]<=.91 or s["n"]>6: note("st range",(sd,s))
        try: json.dumps(b.dev["proc"]); json.dumps(s)
        except Exception as e: note("not json",(sd,str(e)))
        for nid in b.dev["occ"]:
            pass
    for h in hs:
        if h.held and not b.dev.get("broken"):
            ok=b.release(h)
            if not ok or h.held: note("release failed",(sd,h.slot,trail[-8:]))
print("did",dict(did)); print("BAD",dict(bad)); 
for k,v in ex.items(): print(k,"|",str(v)[:600])
print("errors",errors.counts() if callable(getattr(errors,"counts",None)) else errors.counts)

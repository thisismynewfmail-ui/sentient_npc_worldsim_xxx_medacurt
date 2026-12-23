exec(open(__file__.replace('gen','own')).read().split("m=importlib")[0])
KS=K.KS
import copy,random,collections
from sentient.hollow import captive_mind as CM, devices as DV
from kinds import orchard as KO
row=KS.spec("orchard")
def rep(ok,w): print("ok  " if ok else "FAIL",w)
c=K.Ctx("orchard",int(os.environ.get("SEED","5")))
# U2
b=c.bed(mind=False); h=b.put("rested"); t=b.twin(halted=True)
b.run(50); t.run(50)
H2=K.Her(t,h.nid)
def vec(x): 
    d={"body."+k:getattr(x.body,k,None) for k in K._BODY+("bone","blood_loss")}
    d.update({k:v for k,v in x.med.items() if isinstance(v,(int,float)) and not isinstance(v,bool)})
    return d
A,B_=vec(h),vec(H2)
for k in A:
    if A[k] is None or B_.get(k) is None: print("only",k,A[k],B_.get(k)); continue
    d=A[k]-B_[k]
    want=row["med"].get(k,{"in":0})["in"]
    if abs(d-want)>max(.005,.1*abs(want)): rep(False,"U2 %s moved %.4f want %.4f"%(k,d,want))
    elif d: print("   ",k,round(d,4),want)
# U8
def st(b,n): return (copy.deepcopy(b.sm if 0 else b.H.s.npcs.index[n]["med"]),copy.deepcopy(b.dev["st"]),copy.deepcopy(b.dev["proc"]))
out=[]
for steps in (1,1200):
    b=c.bed(mind=False); b.stock("haem",10.); ws=[b.put(w,out=True) for w in ("drained","rested","worst","drained")]
    b.far(1200,steps=steps); out.append([st(b,w.nid) for w in ws]+[b.stock("haem")])
def cmp(a,b,p=""):
    if isinstance(a,dict):
        for k in set(a)|set(b): cmp(a.get(k),b.get(k),p+"."+str(k))
    elif isinstance(a,(list,tuple)):
        if len(a)!=len(b): print("LEN",p)
        for i,(x,y) in enumerate(zip(a,b)): cmp(x,y,p+"[%d]"%i)
    elif isinstance(a,(int,float)) and isinstance(b,(int,float)):
        if abs(a-b)>.01: print("U8 diff",p,a,b)
    elif a!=b: print("U8 diff",p,a,b)
cmp(out[0],out[1]); print("U8 done")
# events, modes
seen=collections.Counter(); modes=collections.Counter(); fired=collections.Counter()
for who in ("rested","fresh","worst","drained","spent","angry","calm","old"):
    b=c.bed(); b.stock("haem",10.)
    ws=b.fill(who,6)
    for i in range(100):
        b.run(6); 
        for w in ws: modes[w.mode]+=1
    for w in b.words() if not isinstance(b.words(),dict) else b.words(): fired[w]+=1
    print(who,[w.mode for w in ws], "said",sum(len(w.said) for w in ws))
print("modes",modes); print("events",fired)
for name in list(row["mind"]["modes"])+list(row["mind"]["events"]):
    fn=KO.REACH.get(name)
    if not fn: continue
    b=c.bed(); b.stock("haem",10.); w=b.put("rested"); hit=None
    for t_ in range(90):
        fn(b,w,t_); b.run(1)
        if w.mode==name or name in w.events: hit=t_;break
    rep(hit is not None,"reach %s at %s (mode %s, m %s)"%(name,hit,w.mode,w.m))
# U-E
b=c.bed(mind=False); b.stock("gel",20.0); b.fill("rested",6); u0={r:b.used(r) for r in ("gel","salt","water","haem")}
b.run(50)
print("used",{r:round(b.used(r)-u0[r],4) for r in u0}, "want gel .3+.025*6 feed, salt .03, water .6")
for w in ["leave"]:
    x=b.fill("rested",0)
b=c.bed(); w=b.put("drained"); b.run(20); b.leave(w); b.run(600); b.come(w); b.run(5)
print("back",{k:round(getattr(w.body,k),3) for k in ("hunger","thirst","energy","temp","blood_loss")}, w.med)
print("snap",b.snap(w)); print("tile",b.tile())
print("REFUSED",dict(DV.REFUSED) if hasattr(DV,"REFUSED") else "", "GUARDED",DV.GUARDED)
import sentient.core.errors as E_; print({k:v for k,v in vars(E_).items() if k.lower().startswith(("count","seen","_seen"))})

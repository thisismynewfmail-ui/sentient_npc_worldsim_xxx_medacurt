# random verbs, wills, bypasses, saves on the String: nobody's strain/energy or exposure ever worse by a player's act; own invariants
import sys,os,random,json
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
from sentient.hollow import dev_galvanic as G, economy as ECO, devices as D
from sentient.items import items as I
from sentient.items.inventory import Inventory
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
V=["cover","lay","closec","lift","free","override","open","tap","ov_open","ov_push","restart","brine","retune","strike","",None,7,{"a":1}]
bad={}; acts={}; raised={}
def pick(R,b):
    if R.random()<.75:
        sl=R.randrange(8); q=G.place(b.dev,sl)
        v="cover" if not (q["cover"] or q["plate"] or q["bridged"]) else "lay" if not q["plate"] and not q["bridged"] else "closec" if not q["bridged"] else "lift" if not q["lifted"] else "free"
        return v,sl
    return R.choice(V if R.random()<.5 else ["tap","open","tap"]),R.randrange(8)
def note(k,x): bad.setdefault(k,[]).append(x)
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    R=random.Random(seed); random.seed(seed); c=Ctx("galvanic",seed=seed)
    b=c.bed(mind=R.random()<.5); w=[]
    for i in range(8):
        if R.random()<.85: w.append(b.put("rested",slot=i,out=R.random()<.3))
    for x in w: x.set(strain=R.uniform(0,.69),grade={"stamina":R.random()})
    b.H.s.player.inv=Inventory(24); b.H.s.player.inv.add(I.make("chitin_plate",20)); b.hive["lumen"]=40
    for st in range(60):
        for x in w:
            if x.held and x.ah is not None and R.random()<.05 and not b.__dict__.get("nomind"):
                x.pin(open=1.0 if R.random()<.3 else 0.0, share=R.random())
        b.run(R.choice((1,5,20,50)))
        ln=b.k.line(b.H,b.hive,b.dev)
        for x in w:
            if x.held and not (0<=x.med.get("strain",0)<=0.7+1e-6): note("strain range",(seed,st,x.med))
        def ex():
            r={}
            for x in w:
                if x.held:
                    r[x.nid]=(b.k.exposure(b.H,b.hive,b.dev,x.slot,x.n,x.sm),ln2.load(x.slot),x.med.get("strain"),x.body.energy if x.n else None)
            return r
        ln2=ln; e0=ex(); v,sl=pick(R,b); arg=None if R.random()<.9 else R.choice([1,"x",1e99,-3,[1]])
        pre=dict(on=b.dev["st"]["on"])
        try: r=b.act(v,slot=sl,arg=arg); acts[(str(v),r.code)]=acts.get((str(v),r.code),0)+1
        except K.Refused as e: acts[(str(v),"refused")]=acts.get((str(v),"refused"),0)+1; continue
        except Exception as e: raised.setdefault((str(v),type(e).__name__,str(e)[:80]),0); raised[(str(v),type(e).__name__,str(e)[:80])]+=1; continue
        ln2=b.k.line(b.H,b.hive,b.dev); e1=ex()
        for n in e1:
            if n not in e0: continue
            for k in ("strain","energy"):
                if e1[n][0][k]>e0[n][0][k]+1e-9: note("exposure "+k,(seed,st,v,e0[n][0],e1[n][0]))
            if e1[n][1]>e0[n][1]+1e-9: note("real load up by "+str(v),(seed,st,round(e0[n][1],3),round(e1[n][1],3)))
            if (e1[n][2] or 0)>(e0[n][2] or 0)+1e-9 or (e0[n][3] is not None and e1[n][3] is not None and e1[n][3]<e0[n][3]-1e-9): note("body",(seed,st,v))
        if b.dev["st"]["on"] and not pre["on"]: note("switched on",(seed,v))
        json.dumps(b.dev)
print("acts",acts); print("raised",raised)
for k,x in bad.items(): print(k,len(x),x[:3])

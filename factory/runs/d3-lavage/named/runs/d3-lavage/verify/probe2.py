import os, sys, random, json, copy, math
R="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-lavage-run"
sys.path[:0]=[R, R+"/tests"]; os.chdir(R)
import kinds as K
from sentient.core import errors
from sentient.hollow import kindspec as KS, panel_math as PM, economy as ECO, devices as D
seed=int(sys.argv[1]) if len(sys.argv)>1 else 5
ctx=K.Ctx("lavage", seed); k=ctx.k
def ws(b): return [w and (round(b.dev["proc"]["d"]-w["o"],2), round(w["q"],3), w["out"] and round(w["out"],1)) for w in b.dev["proc"]["w"]]
print("== A step equivalence, joins inside a beat (work gets the whole beat)")
rng=random.Random(seed); worst=0
for trial in range(60):
    var=rng.choice(["long","short"]); js=sorted(round(rng.uniform(0,40),1) for _ in range(rng.randint(1,4))); T=js[-1]+rng.uniform(1,90)
    res=[]
    for mode in (0,1):
        random.seed(1); b=ctx.bed(var=var,mind=False,near=False); t0=b.now
        b.k.work(b.H,b.hive,b.dev,0.0,t0)
        last=t0
        for j in js:
            if mode:
                while last<t0+j-1e-9:
                    dt=min(1.0,t0+j-last); last+=dt; b.H.s.clock.t=last; b.k.work(b.H,b.hive,b.dev,dt,last)
            b.H.s.clock.t=t0+j; b.put("rested",out=True)
        if mode:
            while last<t0+T-1e-9:
                dt=min(1.0,t0+T-last); last+=dt; b.H.s.clock.t=last; b.k.work(b.H,b.hive,b.dev,dt,last)
        else:
            b.H.s.clock.t=t0+T; b.k.work(b.H,b.hive,b.dev,T,t0+T)
        res.append([(w and (b.dev["proc"]["d"]-w["o"], w["q"], (w["out"]-t0) if w["out"] else None)) for w in b.dev["proc"]["w"]])
    e=0
    for x,y in zip(*res):
        if (x is None)!=(y is None): e=99; continue
        if x is None: continue
        for p,q in zip(x,y):
            if (p is None)!=(q is None): e=max(e,50)
            elif p is not None: e=max(e,abs(p-q))
    if e>worst: worst=e; print(trial,var,"joins",js,"T %.1f"%T,"err %.2f"%e); print("  one",[r and tuple(None if v is None else round(v,2) for v in r) for r in res[0]]); print("  1 s",[r and tuple(None if v is None else round(v,2) for v in r) for r in res[1]])
print("== D exit rule near and far")
rules=KS.exit_rules("lavage",2)
for near in (True,False):
    b=ctx.bed(mind=False,near=near); h=b.put("rested",out=not near); b.run(47)
    c=b.rule_ctx(h.slot)
    print("near" if near else "far", "out", b.k.out(b.dev,h.slot), "held", h.held, [ (w, KS.compile_rule(fn)(c)) for fn,to,w in rules], "end-now", (h.sm.get("taken") or {}).get("end_t",0)-b.now)
print("== E dials: what each moves")
b=ctx.bed(mind=False); h=b.put("rested"); b.run(20)

def diff(x,y,p=""):
    o=[]
    if isinstance(x,dict) and isinstance(y,dict):
        for kk in set(x)|set(y): o+=diff(x.get(kk),y.get(kk),p+"."+str(kk))
    elif x!=y: o.append((p,str(x)[:40],str(y)[:40]))
    return o
for dial,v in (("vap",38.0),("air",0.89),("floor",0.2)):
    t0,v0,bd0=b.tile(),b.k.vals(b.H,b.hive,b.dev,h.slot,h.n,h.sm),b.k.breath(b.hive,b.dev)
    r=b.act("dial",arg=[dial,v]); b.k._publish(b.hive,b.dev)
    print(dial,r,"breath",bd0,b.k.breath(b.hive,b.dev),"tile",[d for d in diff(t0,b.tile())][:6],"vals",[d[0] for d in diff(v0,b.k.vals(b.H,b.hive,b.dev,h.slot,h.n,h.sm))])
print("== F load in the panel", PM.lavage_air_c(0.6), PM.lavage_air_c(0.89))
print("errors", errors.counts())

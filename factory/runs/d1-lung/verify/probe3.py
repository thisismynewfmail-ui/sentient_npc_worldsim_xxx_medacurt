import sys; sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-lung/verify")
import os, math, json, copy, random, traceback
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-lung-server"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from sentient.hollow import economy as ECO, dev_lung as DL, panel as P, devices as D
from sentient.core import errors
Q=dict(fear=0.0,anger=0.0,nausea=0.0)
seed=int(os.environ.get("FUZZ_SEED","5")); random.seed(seed)
ctx=TK.Run("lung",seed,verbose=False).ctx()
def ring(n=6,mind=False,out=False,**kw):
    bed=ctx.bed(mind=mind,**kw); six=[bed.put("rested",out=out,**({} if out else Q)) for _ in range(n)]
    if not mind and not out:
        for h in six: h.med.setdefault("grade",{})["nerve"]=0.5
    bed.run(5); return bed,six
def still(six,**o):
    for h in six:
        if h.held and h.n: h.set(**dict(Q,**o))
def go(name,f):
    print("\n==",name,flush=True)
    try: f()
    except Exception: traceback.print_exc(limit=6,file=sys.stdout)

def closed():
    for secs in (90,300,390):
        for steps in (1,3,secs):
            random.seed(3); bed,six=ring(5,out=True)
            bed.far(secs,steps); pr=bed.dev["proc"]
            print(secs,steps,{k:round(pr[k],5) for k in("rh","per","ph","sync") if k in pr},"mask",bin(bed.dev["st"]["mask"]))
go("closed form",closed)
def flick():
    bed,six=ring(others=("vine","loom") if 0 else ("cradle",))
    for i in range(60):
        still(six)
        for h in six[:2]:
            if h.held: h.set(strike=1.0 if i%2 else 0.0)
        bed.run(6,scale=6)
    print("flicker over",60*6,"s: stutters",bed.dev["st"]["stut"],"fx",len(bed.fx("hollow_strike")),"notes",{k:v.get("strike") for k,v in (bed.hive.get("notes") or {}).items()},"wear",{d["kind"]:d.get("wear") for d in bed.hive["devices"].values()},"log",bed.dev["proc"].get("log"))
go("flicker",flick)
def mindrun():
    for sd in range(4):
        random.seed(1000*seed+sd); bed,six=ring(6,mind=True)
        for h in six: h.set(anger=0.8,fear=0.1)
        modes={}
        for i in range(120):
            bed.run(3)
            for h in six:
                if h.held: modes[h.mode]=modes.get(h.mode,0)+1
        print("organic angry ring seed",sd,"stutters",bed.dev["st"]["stut"],"modes",modes,"rhythm",round(bed.eco["line"]["rhythm"],3),"held",sum(h.held for h in six))
        random.seed(1000*seed+sd); bed,six=ring(6,mind=True); modes={}
        for i in range(120):
            bed.run(3)
            for h in six:
                if h.held: modes[h.mode]=modes.get(h.mode,0)+1
        print("   untouched ring: stutters",bed.dev["st"]["stut"],"modes",modes,"fear",[round(h.feel("fear"),2) for h in six if h.held])
go("organic",mindrun)
def freed():
    bed,six=ring(others=ctx.CARE)
    h=six[0]; print("release by panel",bed.release(h),"mask",bin(bed.dev["st"]["mask"]),"place",bed.dev["proc"]["s"][0],"off",bed.dev["proc"]["off"])
    for w in ("freed","dark","record","floor","bound"):
        bed,six=ring(others=ctx.CARE); six[1].med["grade"]["nerve"]=.5
        b0={k:getattr(six[1].body,k,None) for k in("spo2","nausea","energy","pain")}
        try: r=bed.let_out(six[1],w)
        except Exception as e: r=repr(e)
        bed.run(2); print(w,r,"held",six[1].held,"place",bed.dev["proc"]["s"][1],"mask",bin(bed.dev["st"]["mask"]))
go("ways out",freed)
def save():
    bed,six=ring(); six[0].pin(strike=1.0); six[1].pin(strike=1.0); bed.run(3)
    d=json.loads(json.dumps(bed.dev)); print("json round trip equal",d==json.loads(json.dumps(d)), "proc keys",sorted(d["proc"]))
    bed.hive["devices"][bed.dev["id"]].clear(); bed.hive["devices"][bed.dev["id"]].update(d); bed.run(5); print("runs on, stut",bed.dev["st"]["stut"])
    # an old save's dev with no proc
    bed.dev.pop("proc"); bed.run(5); print("no proc: mask",bin(bed.dev["st"]["mask"]),"st",bed.dev["st"])
    # junk st
    for k in ("still","stut","per","ph","mask","ease"):
        for v in (None,"x",float("nan"),[]):
            t=bed.twin(); t.dev["st"][k]=v; errs=[]; old=errors.report; errors.report=lambda *a,**q: errs.append((a[0],repr(sys.exc_info()[1])[:90]))
            try: t.run(4); t.panel(0,"machine")
            except Exception as e: errs.append(("raise",repr(e)[:90]))
            errors.report=old
            if errs: print("junk st",k,v,len(errs),errs[0])
            if isinstance(t.dev["st"][k],float) and not math.isfinite(t.dev["st"][k]) or t.dev["st"][k] in("x",[],None): print("   stays",k,t.dev["st"][k])
go("saves",save)
def hidden():
    import inspect
    bed,six=ring(); H=bed.H
    from sentient.hollow import alarm as A
    print([n for n in dir(A) if not n.startswith("_")][:20])
    print("alarm before",bed.hive.get("alarm")); 
    for v in ("decouple","valve1","valve2","valve3"): bed.act(v)
    print("alarm after stilling",bed.hive.get("alarm"),"sab",list(bed.eco["sab"]))
go("alarm",hidden)
def twice():
    bed,six=ring()
    for v in ("decouple","valve1","valve2","valve3"): bed.act(v)
    print("offers when stilled",sorted({k[0] for k,o in bed.offers(0).items()}), [ (k,getattr(o,"why",None) if not isinstance(o,dict) else o.get("why")) for k,o in bed.offers(0).items() if k[0] in("valve3","decouple","unmask","free")])
    r=bed.act("valve3"); print("valve3 again",r.ok,r.code,r.text)
    bed.do("restart"); 
    for v in ("decouple","valve1","valve2","valve3"):
        r=bed.act(v); print(v,r.ok,r.code,r.text)
    print("holds",len(bed.eco["hold"]))
go("again",twice)

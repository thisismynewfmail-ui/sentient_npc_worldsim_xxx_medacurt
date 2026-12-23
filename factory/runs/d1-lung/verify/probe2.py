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
def sab():
    bed,six=ring()
    for _ in range(4): still(six); bed.run(50)
    bed.act("decouple"); print("sab after decouple",bed.eco["sab"])
    for _ in range(3): still(six); bed.run(50)
    from sentient.hollow import alloc
    print("rhythm",bed.eco["line"]["rhythm"],"needs",{k:v for k,v in ECO.needs(bed.H,bed.hive).items() if k in("rhythm","pneuma")} if hasattr(ECO,"needs") else "?")
go("sab tags after decouple only",sab)
def closed():
    for steps in (1,12,180,1200):
        random.seed(3); bed,six=ring(5,out=True)
        bed.far(1200,steps); pr=bed.dev["proc"]
        print(steps,{k:round(pr[k],5) for k in("rh","per","ph","sync") if k in pr},"mask",bed.dev["st"]["mask"],"line",bed.eco["line"]["rhythm"])
go("closed form far 1x1200 vs many",closed)
def end():
    # her session ends mid-step out of the world
    for steps in (1,60):
        random.seed(4); bed,six=ring(4,out=True)
        for i,h in enumerate(six):
            tk=h.sm["taken"]; tk["end_t"]=bed.now+100*(i+1)
        bed.far(500,steps); pr=bed.dev["proc"]; print(steps,{k:round(pr[k],5) for k in("rh","per","ph")})
go("sessions ending inside a long step",end)
def stutfar():
    # stutter then away
    bed,six=ring(); six[0].pin(strike=1.0); six[1].pin(strike=1.0); bed.run(3)
    print("stut",bed.dev["st"]["stut"],"events",[(round(t),w) for t,_,w in bed.events][-8:], "wear jolts",{d["kind"]:d.get("wear") for d in bed.hive["devices"].values()})
    bed.run(300); print("both pinned at 1 for 300 s: stutters",bed.dev["st"]["stut"],"brk",bed.dev["proc"]["brk"])
    six[0].unpin(); six[1].unpin(); six[0].set(strike=0.0); six[1].set(strike=0.0)
    n0=bed.dev["st"]["stut"]
    # flicker: strike toggled every 2 s for a real minute at 60x
    for i in range(60):
        for h in six[:2]: h.set(strike=1.0 if i%2 else 0.0)
        bed.run(60,scale=60)
    print("flicker 60 real s at 60x: stutters",bed.dev["st"]["stut"]-n0,"hollow_strike fx",len(bed.fx("hollow_strike")),"notes",{k:v.get("strike") for k,v in (bed.hive.get("notes") or {}).items()},"wear",{d["kind"]:d.get("wear") for d in bed.hive["devices"].values()})
go("stutter storm",stutfar)
def power():
    for how in ("broken","failed","stop","jam","empty"):
        bed,six=ring()
        if how=="broken": bed.dev["broken"]=True
        if how=="failed": bed.band("failed")
        if how=="stop": ECO.sabotage(bed.H,bed.hive,bed.dev,"stop","p",now=bed.now)
        if how=="jam": ECO.sabotage(bed.H,bed.hive,bed.dev,"jam","p",now=bed.now)
        if how=="empty":
            for h in six: bed.H.devices.release(h.n,"freed") if hasattr(bed.H.devices,"release") else None
        ph=bed.dev["st"]["ph"]; bed.run(200); held=[h for h in six if h.held]
        v=bed.k.vals(bed.H,bed.hive,bed.dev,0,six[0].n if six[0].held else None,six[0].sm)
        print(how,"held",len(held),"rh line",bed.eco["line"]["rhythm"],"mask",bed.dev["st"]["mask"],"word",v["word"],"| maskw",v["maskw"],"| gives",v["gives"],"running",ECO.running(bed.dev),"on",bed.dev["st"].get("on"),"sleep",v["sleep"],"chores",bed.open_chores(), "ph moved",bed.dev["st"]["ph"]!=ph)
go("no power, stop, jam, broken",power)
def junk():
    base,six=ring()
    vals=[None,"x",float("nan"),float("inf"),-1e308,[],{}, True,-5,1e18]
    keys=["s","v","rh","per","ph","sync","stut_t","stut_u","brk","log","halt_t","off"]
    bad=0; errs=[]
    old=errors.report
    def rep(what,who=None,**k): errs.append((what,repr(sys.exc_info()[1])[:120]))
    errors.report=rep
    healed=[]
    for key in keys:
        for jv in vals+([[None]*6,[{}]*6,[{"on":1}]*6,["a"]*6] if key in("s","brk","log","v") else []):
            bed=base.twin(); pr=bed.dev["proc"]; pr[key]=copy.deepcopy(jv); errs.clear()
            try:
                bed.run(5); n1=len(errs); e1=errs[:1]; errs.clear(); bed.run(5); n2=len(errs)
                try: bed.panel(0,"machine")
                except Exception as e: n2+=1; errs.append(("panel",repr(e)[:120]))
                L=bed.eco["line"]; st=bed.dev["st"]
                fin=all(math.isfinite(x) for x in (L["rhythm"],L["pneuma"],st["ph"],st["per"],st["rh"],st["pn"]))
                if n1 or n2 or not fin: healed.append((key,repr(jv)[:40],n1,n2,"" if fin else "NOT FINITE",(e1 or errs[:1])))
            except Exception as e: healed.append((key,repr(jv)[:40],"CRASH",repr(e)[:150]))
    errors.report=old
    for h in healed: print("  ",h)
    print("junk cases with errors:",len(healed))
go("junk saves",junk)

import sys, os, json, copy, math, collections, traceback
sys.path[:0]=[os.getcwd()+"/tests", os.getcwd()]
sys.dont_write_bytecode=True
from kinds import Ctx
from sentient.hollow import economy as ECO, kindspec as KS, dev_ganglion as G
from sentient.core import errors
only=set(sys.argv[1:])
def sec(f):
    if only and f.__name__ not in only: return
    print("=====",f.__name__,flush=True)
    try: f()
    except Exception: traceback.print_exc()
C=lambda s=5: Ctx("ganglion",seed=s)
@sec
def mixed_broken():
    for which in (0,1):
        b=C().bed(mind=False); d=KS.deck_index(b.dev)
        others=[b.device("ganglion",deck=x+1) for x in range(3) if x!=d]
        two=b.device("ganglion",deck=d+1); ds=sorted([b.dev,two],key=lambda x:x["id"])
        ws=[b.put("rested",dev=x) for x in ds]
        b.run(100); l0=b.line("nerve")
        b.let_out(ws[which],"broken") if hasattr(b,"let_out") else None
        ds[which]["broken"]=True; ECO.invalidate(b.hive); b.run(200)
        l1=b.line("nerve"); ds[1-which]["broken"]=True; ECO.invalidate(b.hive); b.run(300)
        print("first" if which==0 else "second","of two broken:",round(l0,3),"->",round(l1,3),"both broken ->",round(b.line("nerve"),3))
    # broken with a woman still in it, then mended
    b=C().bed(mind=False); h=b.put("rested"); b.run(100); b.dev["broken"]=True; ECO.invalidate(b.hive); b.run(200); x=b.line("nerve"); b.dev["broken"]=False; ECO.invalidate(b.hive); b.run(300); print("broken with her in it",round(x,3),"mended",round(b.line("nerve"),3))
    # rod ground on the only knot of hive, then broken: silence must stand its hour, then 0.5
@sec
def fast():
    for sc in (1.0,20.0,60.0,200.0):
        b=C().bed(); d=KS.deck_index(b.dev)
        ds=[b.dev]+[b.device("ganglion",deck=d+1) for _ in range(3)]
        ws=[b.put("angry",dev=x) for x in ds]; ts=[]
        for i in range(60):
            for w in ws:
                if w.ah: w.dev["proc"]["s"][0].update(ns=0.0,done=False); w.ah.update(ns=0.0,end_t=b.now+1e6); w.set(energy=0.95,anger=1.0,fear=0.1)
            b.run(sc,scale=sc); ts.append(len(b.fx("hollow_scream")))
        print("x",sc,"4 knots 60 real s: shrieks",ts[-1],"max in 3 s",max(ts[i+3]-ts[i] for i in range(57)),"logs",sum(len(x.get("log") or ()) for x in ds),"events",collections.Counter(w for _,_,w in b.events))
@sec
def reload_rt():
    b=C().bed(mind=False); h=b.put("rested"); b.run(20); h.pin(scream=1.0); b.run(60); n0=len(b.fx("hollow_scream"))
    for k in list(b.dev["proc"].get("rt",{})): b.dev["proc"]["rt"][k]=1e7
    b.run(120); print("after a reload with later stamps",n0,"->",len(b.fx("hollow_scream")))
    json.dumps(b.hive)
@sec
def quiet_states():
    def power(b): b.eco["power"]=0
    for name in ("shunt","rod","broken","off","fearshunt"):
        tot=collections.Counter(); said=[]
        for seed in range(6):
            b=C(seed).bed(); h=b.put("angry" if seed%2 else "rested"); b.run(6)
            if name in("shunt","fearshunt"): b.act("shunt",0)
            if name=="rod": b.equip(); b.act("cap"); b.wait(3); b.run(3); b.act("rod")
            if name=="broken": b.dev["broken"]=True
            if name=="off": b.dev["st"]["on"]=False
            b.run(3); n0=len(h.said)
            for i in range(40):
                if name=="fearshunt": h.set(fear=0.9)
                elif seed%2: h.set(anger=1.0)
                b.run(1); tot[h.mode]+=1
            said+=[str(x) for x in h.said[n0:]]
        v=b.panel(0,"held").vals
        print(name,dict(tot),"|",v.get("word"),"|",b.k.body_text(h.n,b.now) if h.ah else "-"); print("   ",said[:4])
@sec
def owed():
    b=C().bed(mind=False); h=b.put("rested",out=True); b.far(300,3); b.let_out(h,"record"); print(b.dev["proc"].get("owed"))
    d2=json.loads(json.dumps(b.dev)); b.dev.clear(); b.dev.update(d2)
    b.come(h); e0=h.n.body.energy; b.run(2); print("reloaded, back",round(e0,3),"->",round(h.n.body.energy,3),b.dev["proc"].get("owed"))
    for v in (None,5,"x",[],{"a":1},{"a":[float("nan"),1]},{"a":[1,float("inf")]},{None:[1,2]}):
        b.dev["proc"]["owed"]=v
        try: b.run(3); b.let_out
        except Exception as e: print("RAISE",v,e)
    b=C().bed(mind=False); h=b.put("rested",out=True); b.far(300,3); b.let_out(h,"record"); b.far(500,4); b.run(1); print("rested ten hours beyond sight:",b.dev["proc"].get("owed"))
@sec
def junk_hold():
    seen=[]; r=errors.report; errors.report=lambda what,*a,**k: seen.append(what); n=0;bad=[]
    J=[None,"x",float("nan"),float("inf"),-5,[],{},[1],{"a":1},1e300,True]
    for key in ("ns","ord_n","gl","q","fil","scream","tap","scream_t","order_t"):
        for v in J:
            b=C().bed(); h=b.put("rested"); b.run(3); h.ah[key]=copy.deepcopy(v); n+=1
            try: b.run(5); b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); b.k.body_text(h.n,b.now); b.k.snap(b.H,b.dev,0,h.n,h.ah)
            except Exception as e: bad.append((key,v,repr(e)[:80]))
    for whole in (None,5,"x",[]):
        for f in ("proc","st"):
            b=C().bed(); h=b.put("rested"); b.run(3); b.dev[f]=whole; n+=1
            try: b.run(5); b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
            except Exception as e: bad.append((f,whole,repr(e)[:80]))
    errors.report=r; print(n,"cases; raised",bad[:12],len(bad),"reported",collections.Counter(seen))
@sec
def spent_then():
    b=C().bed(); h=b.put("rested"); b.run(3); b.dev["proc"]["s"][0]["done"]=True; b.run(5)
    print("spent word",b.panel(0,"held").vals.get("word"),"load",b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["load"],h.mode, "st",b.dev["st"])
    for ns in (0,0.1,0.3,0.45,0.59): 
        b=C().bed(mind=False); h=b.put("rested"); b.run(2); h.set(ns=ns); b.run(1); v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); print(ns,"load",v["load"],"rate",v["rate"],end="; ")
        for i in range(10): b.act("dial",None,["damp",1.0]); b.wait(1.0)
        print("damped load",b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["load"])

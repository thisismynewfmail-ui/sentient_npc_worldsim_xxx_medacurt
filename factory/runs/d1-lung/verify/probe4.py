import os, sys, random, json, math, time, traceback
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-lung-server"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from sentient.hollow import economy as ECO, panel as P, dev_lung as DL, alarm as A
from sentient.core import errors
Q=dict(fear=0.0,anger=0.0,nausea=0.0)
ctx=TK.Run("lung",int(os.environ.get("FUZZ_SEED","9")),verbose=False).ctx()
def ring(n=6,mind=False,**kw):
    bed=ctx.bed(mind=mind,**kw); six=[bed.put("rested",**Q) for _ in range(n)]
    for h in six: h.med.setdefault("grade",{})["nerve"]=0.5
    bed.run(5); return bed,six
def still(six):
    for h in six:
        if h.held and h.n: h.set(**Q)
def go(n,f):
    print("\n==",n,flush=True)
    try: f()
    except Exception: traceback.print_exc(limit=5,file=sys.stdout)
def offers(bed,s): return {k:(o if isinstance(o,(str,int)) else getattr(o,"why",o)) for k,o in bed.offers(s).items()}
def again():
    bed,six=ring()
    for v in ("decouple","valve1","valve2","valve3"): bed.act(v)
    v=bed.k.vals(bed.H,bed.hive,bed.dev,0,six[0].n,six[0].sm); print("stilled panel:",{k:v[k] for k in("maskw","word","vines","gives","waits","still","sleep")})
    for _ in range(2): bed.run(30)
    print("a Wright",bed.do("restart"),"holds",len(bed.eco["hold"]))
    v=bed.k.vals(bed.H,bed.hive,bed.dev,0,six[0].n,six[0].sm); print("restarted, still held down:",{k:v[k] for k in("maskw","word","vines","gives","waits","still","sleep")},"pneuma",bed.eco["line"]["pneuma"])
go("stilled, restarted",again)
def after_new():
    # one valve shut, then the Cantor puts a new woman in
    bed,six=ring(5); bed.act("decouple"); bed.act("valve1"); h=bed.put("rested",**Q); bed.run(3)
    print("newcomer's mask on",bed.dev["proc"]["s"][h.slot]["on"],"pneuma units",bed.k.eco_units(bed.hive,bed.dev,"pneuma",ECO.occ_of(bed.H,bed.dev)[bed.dev["id"]]))
    print({k[0]:o for k,o in offers(bed,h.slot).items()})
go("a newcomer in a half-stilled lung",after_new)
def ease_reasons():
    bed,six=ring(); h=six[0]; DLk=bed.k
    print("eased by the floor ->",DLk.ease(bed.H,bed.hive,bed.dev,h.slot,h.n,h.ah,1.0,bed.now),"why",bed.dev["proc"]["s"][h.slot]["why"])
go("floor ease",ease_reasons)
def dial():
    bed,six=ring(); r=bed.act("dial",arg=["ease",0.6]); print("dial",r.ok,r.code,r.text)
    p=bed.panel(0,"machine"); print("dial val",P.dial(bed.dev,"ease"),"chores",bed.open_chores())
    for a in (["ease",1.0],["ease",0.1],["ease",float("nan")],["ease","x"],["ease",None],["nope",0.5],None,{},["ease",[1]]):
        r=bed.act("dial",arg=a); print("  ",a,r.ok,r.code,"->",P.dial(bed.dev,"ease"))
    print("restart leaves dial",bed.k.waits(bed.dev))
go("dial and junk",dial)
def junkmsg():
    bed,six=ring(); H=bed.H; st0=json.dumps(bed.dev,default=str)
    verbs=["restart","follow","","unmask","valve3","free","__class__",None,5,{},[],"ov_push","override","dial","work","ease","emergency","stutter"]
    n=0
    for v in verbs:
        for slot in (-1,99,None,"x",1.5,True,float("nan"),[],3):
            for arg in (None,"x",[1,2],{"a":1}):
                try:
                    r=H.devices.act(None,"p",bed.dev["id"],v,slot,arg) if False else bed.act(v,slot,arg); n+= bool(r.ok)
                    if r.ok and v not in("unmask","free","override"): print("accepted",v,slot,arg,r.text)
                except Exception as e: print("raise",v,slot,arg,type(e).__name__,str(e)[:80]); break
    print("accepted",n,"held",sum(h.held for h in six))
go("junk acts",junkmsg)
def drain():
    # shared: strain, energy across 8 gh near
    bed,six=ring(); a={k:getattr(six[0].body,k) for k in("energy","spo2","temp","hunger","thirst","pain","head_pain","fatigue") if hasattr(six[0].body,k)}
    for _ in range(8): still(six); bed.run(48,scale=4)
    print(a,"->",{k:round(getattr(six[0].body,k),3) for k in a} if six[0].n else "gone")
go("a whole session",drain)
def perf():
    bed,six=ring(); k=bed.k; n=400
    for _ in range(3):
        t=time.process_time()
        for i in range(n): k.vals(bed.H,bed.hive,bed.dev,i%6,six[i%6].n,six[i%6].sm)
        print("vals() %.4f ms"%((time.process_time()-t)/n*1e3),end="  ")
    print()
go("vals cost",perf)

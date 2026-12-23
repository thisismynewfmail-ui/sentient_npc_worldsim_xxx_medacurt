import sys, json, copy, math, random
E='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d5-consoler'
sys.path[:0]=[E+"/tests",E]
import kinds as K
from kinds import *
from sentient.core import errors
import importlib
C=importlib.import_module("kinds.consoler")
seed=int(sys.argv[1]) if len(sys.argv)>1 else 5150
def sec(t): print("\n== "+t)
def ctx(): return K.Ctx("consoler",seed)
with K.as_live("consoler"):
    x=ctx(); k=x.k
    def guard(name,f):
        sec(name)
        try: f()
        except Exception:
            import traceback; traceback.print_exc()
    def v(b,h): return k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
    def catchup():
        near,far=x.beds(2,mind=False)
        a=near.put("rested",fear=0.9); b=far.put("rested",fear=0.9)
        for h in (a,b): h.n.mind.stress=0.8
        near.run(5); far.run(5)
        print("before",a.feel("fear"),b.feel("fear"),b.med)
        far.leave(b); far.far(50.0); far.come(b); far.run(1)
        near.run(51)
        print("near fear %.3f stress %.3f hush %.4f"%(a.feel("fear"),a.n.mind.stress,a.med.get("hush",0)))
        print("far  fear %.3f stress %.3f hush %.4f"%(b.feel("fear"),b.n.mind.stress,b.med.get("hush",0)), b.med.get("calls"))
        print("end",a.ah["end_t"],b.ah["end_t"],"exit",k.exit_t(near.H,near.hive,near.dev,0,a.n,a.sm),k.exit_t(far.H,far.hive,far.dev,0,b.n,b.sm))
        print("events", b.events)
    guard("catch-up: an hour away",catchup)
    def eased():
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(12)
        print("tick st",b.dev["st"], {q:v(b,h)[q] for q in("down","takes","hush_rate","left","word","handword")})
        h.set(blood_loss=0.24); b.run(4)
        f0,h0=h.feel("fear"),h.med.get("hush")
        print("ease flag",(h.ah or {}).get("ease"),h.held)
        if h.held:
            b.run(10); print("fear moved",f0-h.feel("fear"),"hush moved",h.med.get("hush")-h0,b.dev["st"],{q:v(b,h)[q] for q in("down","takes","hush_rate","left","word","handword")}, "expo",k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm))
            print("calm line units", ECO.made(b.H,b.hive,b.dev,"calm",1.0))
    guard("vital-floor ease: does the panel tell the truth",eased)
    def eased2():
        for lo in (0.12,0.15,0.18,0.2,0.22):
            b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(12); h.set(blood_loss=lo); b.run(3)
            print(lo,h.held,(h.ah or {}).get("ease"), {q:v(b,h)[q] for q in("down","takes","word","handword")} if h.held else "")
            if h.held and h.ah.get("ease"):
                f0=h.feel("fear"); m0=h.med.get("hush"); b.run(10); print("  10 s: fear -%.4f hush +%.5f; panel down=%s exposure=%s"%(f0-h.feel("fear"),h.med.get("hush")-m0,v(b,h)["down"],k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm)))
    guard("ease sweep",eased2)
    def dialonly():
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(5)
        r=b.act("dial",None,["under",0.0]); print("dial",r, b.dev.get("p"),b.dev.get("p_low"))
        r=b.act("dial",None,["under",1.0]); print("dial up",r, b.dev.get("p"))
        b.let_out(h,"freed"); b.run(5); print("eased",k.is_eased(b.dev),"chores",b.open_chores())
        b.run(50*4,scale=1.0); print("after 4 gh, unseen?",b.dev.get("p"))
    guard("dial only",dialonly)
    def reedwhose():
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); a=C._kin_voice(b,h); b.run(20)
        print("vc",b.dev["st"],b.dev["proc"].get("vo"),b.dev["tray"],b.stock("voices"))
        b.let_out(h,"freed"); b.run(3); print("empty",b.dev["tray"],b.stock("voices"),b.dev["proc"].get("vo"))
        h2=b.put("rested",fear=0.9); a2=C._kin_voice(b,h2,name="Bertha"); s0=b.stock("voices"); b.run(20)
        print("second woman",b.dev["proc"].get("vo"),b.dev["st"]["vc"],"drawn",s0-b.stock("voices"),b.dev["tray"])
    guard("one reed, two women",reedwhose)
    def save():
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); C._kin_voice(b,h); b.run(20); b.act("lift",0); b.run(3)
        d=json.loads(json.dumps(b.dev)); print("roundtrip equal",d==b.dev, d["proc"])
        b.leave(h); b.come(h); b.run(20); print("events",h.events,b.dev["st"],"errors")
        # hostile/old save proc
        for bad in (None,[],"x",{"s":"no","vo":5,"song":"nan","plain":"yes"},{"s":{"nid":h.nid},"vo":"q","song":float("nan")}):
            b.dev["proc"]=copy.deepcopy(bad)
            for nm,f in (("work",lambda:k.work(b.H,b.hive,b.dev,1.0,b.now)),("vals",lambda:v(b,h)),("tick",lambda:k.tick(b.H,b.hive,b.dev,0,h.n,h.ah,1.0,b.now)),("bg",lambda:k.bg(b.H,b.hive,b.dev,0,h.nid,h.sm,1.0,b.now))):
                try: f()
                except Exception as e: print(repr(bad)[:50],nm,type(e).__name__,e)
    guard("save",save)
    def junk():
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(5); p=b.panel(0)
        s0=json.dumps(b.dev["proc"],sort_keys=True); end=h.ah["end_t"]
        for verb in ("speak","dial","song","lift","plain","attune","restart","collar","free","override","","__class__",None,7):
            for arg in (float("nan"),float("inf"),"breathe","kill",[1],["under",float("nan")],["under",-5],["under",2],["under","1"],["nope",0],{"a":1},[None,None,None],[9,9,9],"x"*5000):
                if verb in("lift","plain","override","free"): continue
                try: p.raw(verb,0,arg)
                except Exception as e: print("EXC",verb,repr(arg)[:40],type(e).__name__,e)
        print("proc same",s0==json.dumps(b.dev["proc"],sort_keys=True),"p",b.dev.get("p"),"held",h.held,"end",end,h.ah["end_t"],"phrase",h.ah.get("phrase_ev"))
        for ph in ("help","hold","name","look","breathe"):
            b.run(61); r=b.act("speak",0,ph); print(ph,r.ok,r.code,r.text)
    guard("junk",junk)
    def ends():
        rnd=random.Random(seed); worst=0
        for i in range(60):
            b=x.bed(mind=False); h=b.put("rested",fear=rnd.uniform(.26,.95)); b.run(rnd.randint(3,30))
            if rnd.random()<.5:h.set(turn=rnd.random())
            for j in range(4):
                vb,arg=rnd.choice([("lift",None),("plain",None),("silence",None),("reed",None),("pith",None),("dial",["under",round(rnd.random(),2)]),("song",C._tune(b))])
                e0=h.ah["end_t"]; ex=k.exit_t(b.H,b.hive,b.dev,0,h.n,h.sm); fin=min(e0,ex or 1e18)
                r=b.act(vb,0 if vb=="lift" else None,arg)
                if not h.held: break
                ex2=k.exit_t(b.H,b.hive,b.dev,0,h.n,h.sm); fin2=min(h.ah["end_t"],ex2 or 1e18)
                if fin2>fin+1e-6: worst=max(worst,fin2-fin); print("LATER",vb,arg,r,fin,fin2)
                b.run(2)
        print("worst lengthening",worst)
    guard("ends",ends)
    def exits():
        for way in K.WAYS:
            b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(15)
            try:
                b.let_out(h,way); b.run(2); print(way,"held",h.held,b.dev["st"],{q:b.dev["proc"].get(q) for q in("s","vo")})
            except Exception as e: print(way,type(e).__name__,e)
        b=x.bed(mind=False)
        for who,o in (("minor",{"age":17.9}),):
            print(who,b.try_put("rested",age=17.9), b.try_put("rested",age=17.9,out=True))
    guard("exits, minors",exits)
    def day():
        b=x.bed(mind=False); h=b.put("rested",fear=.9,out=True); m0=dict(h.sm.get("med") or {}); b.far(1200.0)
        print("one-day step hush",m0.get("hush"),h.sm.get("med",{}).get("hush"),h.sm["med"].get("calls"),h.held,b.dev["st"],b.dev["proc"])
    guard("a day out of the world",day)
sec("errors"); print(getattr(errors,"counts",None) or [a for a in dir(errors) if not a.startswith("__")])

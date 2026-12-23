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
    def v(b,h): return k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
    def guard(name,f):
        sec(name)
        try: f()
        except Exception:
            import traceback; traceback.print_exc()
    def eased():
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(12); h.pin(blood_loss=0.375); b.run(3)
        print("held",h.held,"ease",(h.ah or {}).get("ease"),h.body.blood_loss if h.held else "")
        if h.held and h.ah.get("ease"):
            f0=h.feel("fear"); m0=h.med.get("hush"); b.run(10)
            print("10 s eased: fear -%.4f hush +%.5f | st %s | panel %s | exposure %s"%(f0-h.feel("fear"),h.med.get("hush")-m0,b.dev["st"],{q:v(b,h)[q] for q in("down","takes","hush_rate","left","word","handword","humword")},k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm)))
            hist={}
            c=x.bed(mind=False); g=c.put("rested",fear=0.9); c.run(15); g0=g.feel("fear"); c.run(10); print("control not eased fear -%.4f"%(g0-g.feel("fear")))
    guard("ease",eased)
    def speak():
        b=x.bed(mind=True); h=b.put("rested",fear=0.9); b.run(5)
        for ph in ("help","hold","name","look","breathe","help"):
            r=b.act("speak",0,ph); f0=h.feel("fear"); b.run(1); print(ph,r.ok,r.code,r.text,b.dev["st"]["ph"],"fear",round(f0,3),round(h.feel("fear"),3)); b.run(70)
        print(h.said[-6:]); print(b.dev.get("log",[])[-5:])
    guard("speak",speak)
    def icare():
        for scn in ("normal","dark"):
          for verb,arg,slot in (("lift",None,None),("plain",None,None),("silence",None,None),("song","T",None),("dial",["under",0.0],None),("speak","help",0),("reed",None,None),("pith",None,None),("collar","K",None),("override",None,0)):
            bs=x.beds(2,mind=True); hs=[]
            for b in bs:
                random.seed(seed); b.equip("iron_plate") if False else None
                h=b.put("rested",fear=0.7); C._kin_voice(b,h); b.run(16); hs.append(h)
                if scn=="dark": b.bank(0.0)
            a,b=bs
            if arg=="T": arg=C._tune(b)
            if arg=="K": arg=P.clue_st(b.H,b.hive,b.dev)["collar"]
            try:r=b.act(verb,slot,arg)
            except Exception as e:r=type(e).__name__+str(e)
            t0=b.now; e=[h.ah["end_t"] if h.held else None for h in hs]
            random.seed(1); a.run(100); random.seed(1); b.run(100)
            m=lambda h:(round(h.med.get("hush",0),4),round((h.med.get("calls")or{}).get("ward",0),4),round(h.feel("fear"),3),round(h.n.mind.stress,3),h.held)
            print(scn,verb,r,"ends",e,"| twin",m(hs[0]),"| acted",m(hs[1]))
    guard("twins 2 gh",icare)
    def modes():
        from collections import Counter
        for tags in ({"fear":.9},{"fear":.3,"anger":.8},{"sadness":.9,"fear":.3},{"fear":.1,"curiosity":.9}):
            b=x.bed(mind=True); h=b.put("rested",**tags); c=Counter()
            for i in range(90): b.run(1); c[h.mode]+=1
            print(tags,dict(c),h.ah.get("turn"),"fear",round(h.feel("fear"),3))
    guard("modes",modes)

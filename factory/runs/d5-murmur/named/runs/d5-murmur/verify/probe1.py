"""Adversarial probes of the murmur's server side (verifier)."""
import sys, os, copy, json, math, random, traceback
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from kinds import D, ECO, KS, P
from sentient.core import errors
from sentient.hollow import dev_murmur as M, ambient as AMB
errs=[]
_r=errors.report
def rep(*a,**k):
    errs.append((a, repr(sys.exc_info()[1]))); 
errors.report=rep
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 31337
c=K.Ctx("murmur",SEED); GH=50.0
def flags(h,**k): h.ah.update(k)
def sec(n): print("\n== "+n); errs.clear()
def done(): print("   errors:", errs[:4])

sec("A ambient record: leaves / silence / cowl / 2nd empty conduit")
b=c.bed(mind=False); h=b.put("rested"); o=b.put("rested",dev=b.device("frame",deck=1),fear=.8)
flags(h,hope=0.,silence=0.); b.run(60)
print("speaking:",[r.get("murmur") for r in AMB._recs(b.hive)])
flags(h,silence=1.); b.run(60)
for i in range(3): AMB.update(b.H,b.hive,b.now)
print("silent 60 s:",[r.get("murmur") for r in AMB._recs(b.hive)])
flags(h,silence=0.); b.run(30); print("cowl:",b.act("cowl").ok); b.run(60); AMB.update(b.H,b.hive,b.now)
print("cowl up 60 s:",[r.get("murmur") for r in AMB._recs(b.hive)])
b.release(h); b.run(60); AMB.update(b.H,b.hive,b.now)
print("seat empty 60 s:",[r.get("murmur") for r in AMB._recs(b.hive)])
b=c.bed(mind=False); d2=b.device("murmur"); h=b.put("rested"); flags(h,hope=0.,silence=0.); b.run(61); a=[r.get("murmur") for r in AMB._recs(b.hive)]
AMB._DECKS.clear(); AMB.update(b.H,b.hive,b.now)
print("one of two conduits empty:",a,"after update",[r.get("murmur") for r in AMB._recs(b.hive)]); done()

sec("B junk in the saved proc / st / med")
for junk in ("x", None, [], float("nan"), float("inf"), -1e30, True, {"a":1}):
  for path in ("s","cowl_t","rest_t","wet_t","said","fear","spoken","restless","ph","cut","hope","hoarse","proc_s_item"):
    b=c.bed(mind=False); h=b.put("rested"); b.run(3)
    pr=b.dev["proc"]
    if path=="s": pr["s"]=copy.deepcopy(junk)
    elif path=="proc_s_item": pr["s"]=[copy.deepcopy(junk)]
    elif path in ("spoken","restless"): pr[path]=copy.deepcopy(junk)
    elif path in ("ph","cut","hope"): b.dev["st"][path]=copy.deepcopy(junk)
    elif path=="hoarse": h.med["hoarse"]=copy.deepcopy(junk)
    else: pr["s"][0][path]=copy.deepcopy(junk)
    errs.clear()
    try: b.run(20); b.panel(0,"held"); b.act("rest"); b.run(5)
    except Exception as e: errs.append(("RAISED",repr(e)))
    if errs: print("  ",path,repr(junk),len(errs),errs[0][-1][:110])

sec("C cut args")
for a in (None,True,False,0,4,-1,1.0,"1",[1],{"d":1},float("nan"),1e99,1,1,2,3,3):
    b2=globals().setdefault("bx",None)
    if b2 is None: bx=b2=c.bed(mind=False); hx=b2.put("rested"); b2.run(5)
    k0=M.cut_bits(b2.hive,b2.dev)
    try:
        r=b2.act("cut",arg=a); print("  ",repr(a),r.ok,r.code,r.text,k0,"->",M.cut_bits(b2.hive,b2.dev))
    except Exception as e: print("   RAISED",repr(a),repr(e))
    b2.wait(10)
    errs and print("   err",errs[-1])
print("  alarm",b2.hive.get("alarm")); done()

sec("D direct engine junk messages")
b=c.bed(mind=False); h=b.put("rested"); b.run(5); s0=copy.deepcopy(b.dev["st"]); m0=copy.deepcopy(h.med)
for v in ("speak","hope","say","phrase","start","restart","service","mend","dial","override","cut","cowl","free","rest ","REST",None,7,["rest"]):
    try: r=b.act(v); print("  ",v,r.ok,r.code,(r.text or "")[:50])
    except Exception as e: print("   RAISED",v,repr(e)[:90])
done()

sec("E near/far same life, step sizes")
def life(step,out=True,prep=None,secs=140.):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=out)
    if prep: prep(b,h)
    n=int(round(secs/step))
    for i in range(n): b.run(step,every=step,scale=step) if False else b.run(step,every=step)
    pr=b.dev["proc"]; return dict(hoarse=round(h.med["hoarse"],4),spoken=round(pr["spoken"],2),restless=round(pr.get("restless",0.),3),ph=b.dev["st"]["ph"],note=((b.hive.get("notes") or {}).get(h.nid) or {}))
for st in (1.,5.,35.,70.,140.): print("  ",st,life(st))
def cutall(b,h):
    for d in (1,2,3): b.effect("cut",arg=d)
for st in (1.,5.,35.,70.,140.): print("   all cut",st,life(st,prep=cutall))
def allrest(b,h):
    b.k.place(b.dev).update(rest_t=b.now+50,wet_t=b.now+100)
for st in (1.,5.,35.,70.,140.): print("   rest+wet",st,life(st,prep=allrest))
done()

sec("F far listeners: hope of women out of the world, step sizes; near at 60x clock")
def far(step,secs=140.):
    b=c.bed(mind=False,near=False); h=b.put("rested"); o=b.put("rested",dev=b.device("frame",deck=1),out=True)
    o.sm["soc"]={"h":0.4}; flags(h,hope=1.,silence=0.)
    b.run(secs,every=step); return round(o.sm["soc"].get("h"),4)
for st in (1.,5.,35.,70.): print("  ",st,far(st))
def near_scale(sc):
    b=c.bed(mind=False); h=b.put("rested"); o=b.put("rested",dev=b.device("frame",deck=1),fear=.9); o.n.hollow_cm={"hope":.4}; flags(h,hope=1.,silence=0.)
    ev0=len(b.events); b.run(140,scale=sc,every=max(.5,sc*.5)); 
    from collections import Counter
    return round(o.n.hollow_cm["hope"],3), round(o.feel("fear"),3), dict(Counter(w for _,_,w in b.events)), b.dev["st"]["ph"]
for s_ in (1.,5.,20.,60.): print("   scale",s_,near_scale(s_))
done()

sec("G player loops: rest forever, cowl cycles; hold length, note")
b=c.bed(mind=False); h=b.put("rested"); flags(h,hope=0.,silence=0.); b.run(60); e0=h.ah.get("end_t"); n=0
for i in range(60):
    if not h.held: break
    n+=int(b.act("rest").ok); b.run(2)
print("  rests",n,"end_t",e0,"->",(h.ah or {}).get("end_t"),"held",h.held,"restless",b.dev["proc"].get("restless"),"notes",(b.hive.get("notes") or {}).get(h.nid)); done()

sec("H power gone / broken: is she blamed?")
b=c.bed(mind=False); h=b.put("rested"); flags(h,hope=0.,silence=0.); b.run(60); b.bank(0.0); b.band("shed"); b.run(110)
print("  shed:",b.rate(),"calm",[round(b.line("calm",deck=d),3) for d in (1,2,3)],"restless",round(b.dev["proc"]["restless"],2),"held",h.held,"notes",(b.hive.get("notes") or {}).get(h.nid),"hoarse",h.med["hoarse"], "log",[e["text"] for e in b.D.logs.get(b.dev["id"],[])][-3:]); done()

sec("I log ring after 3 minutes")
b=c.bed(mind=False); h=b.put("rested"); flags(h,hope=0.,silence=0.); b.run(5); b.act("cut",arg=1); b.run(145)
print("  ",[e["text"] for e in b.D.logs[b.dev["id"]]]); done()

sec("J water: unconscious / out of world / thirst; cooldown")
b=c.bed(mind=False); h=b.put("rested"); b.run(5); h.body.consciousness=.2; r=b.act("water"); print("   unconscious",r.ok,r.code,r.text)
b=c.bed(mind=False); h=b.put("rested",out=True); b.run(5); r=b.act("water"); print("   out",r.ok,r.code,r.text); r=b.act("water"); print("   again",r.ok,r.code,r.text); done()

sec("K two occupied conduits: units, double hearing")
b=c.bed(mind=False); d2=b.device("murmur"); h=b.put("rested"); h2=b.put("rested",dev=d2); flags(h,hope=0.,silence=0.); flags(h2,hope=0.,silence=0.); b.run(145)
print("   calm",[round(b.line("calm",deck=d),3) for d in (1,2,3)]); 
b.act("cut",arg=1); h.ah["end_t"]=h2.ah["end_t"]=b.now+150; b.run(60); print("   cut A deck1",[round(b.line("calm",deck=d),3) for d in (1,2,3)]); done()

sec("L save round trip mid rest")
b=c.bed(mind=False); h=b.put("rested"); flags(h,hope=0.,silence=0.); b.run(30); b.act("rest"); b.run(3); s=json.dumps(b.hive,default=str); print("   json ok",len(s),"proc",json.dumps(b.dev["proc"])); done()
sec("M emergency"); b.k.emergency(b.H,b.hive,b.dev,0); b.run(5); print("  ",b.dev["proc"]["s"][0],h.held); 
for w in ("freed","dark","broken","floor","bound","record"):
    b=c.bed(mind=False); h=b.put("rested"); b.run(30); m=copy.deepcopy(h.med)
    try: b.let_out(h,w); print("  ",w,h.held,b.dev["proc"]["s"],b.dev["st"],round(h.med.get("hoarse",0)-m["hoarse"],4))
    except Exception as e: print("  ",w,"RAISED",repr(e)[:120])
done()

import sys,os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../verify/probe1.py")).read().split('@P_("P1')[0])
@P_("S1 salt 40 s; across towns; save-restore; clock")
def _():
    import json
    b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(5)
    L=b.eco["study"]["lexicon"]; L.update(a=.9,t1=.9); n=0
    for i in range(40): n+=bool(b.act("salt")); b.run(1)
    print("salts in 40 s",n,lex(b),"fresh",b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["fresh"])
    b.dev["proc"]=json.loads(json.dumps(b.dev["proc"])); print("after reload",bool(b.act("salt")))
    b.run(8); print("49 s+",bool(b.act("salt"))); b.run(3); print("51 s",bool(b.act("salt")))
    b.run(3); r=b.act("salt",slot=None) if False else b.act("salt"); print("again",bool(r),r.text)
@P_("S2 unconscious: dozing off mid-turn, wake up, out of the world")
def _():
    b=bed(mind=True); b.equip(); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(6)
    pr=b.dev["proc"]; n0=pr["n"]; l0=lex(b)
    for i in range(20): h.body.consciousness=0.05; h.body.unconscious=True; b.run(1)
    print("n",n0,pr["n"],"lex up",[k for k in lex(b) if lex(b)[k]>l0.get(k,0)],"st",b.dev["st"],b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["word"], "lamp",b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["horn"])
    r=b.act("water"); print("water",r.ok,r.code,r.text)
    h.body.consciousness=1.0; h.body.unconscious=False; b.run(12); print("woken n",pr["n"], "hoarse",h.med["hoarse"])
@P_("S2b out of world asleep/failing/unconscious record")
def _():
    b=bed(mind=False); b.away(); h=b.put("rested",out=True); b.dev["proc"]["load"]=12
    print({k:v for k,v in h.sm.items() if k in("con","uncon","body","ahold")})
    b.far(20,20); print("n",b.dev["proc"].get("n"))
@P_("S4 partial silence and lies: shares, independence")
def _():
    d={"id":"h1:lexicon:1"}; N=4000
    for m,l in((.5,.5),(.3,.7),(.7,.2),(.15,.1)):
        M=[LX._draw(d,i,"|mute")<m for i in range(N)]; Q=[LX._draw(d,i,"")<l for i in range(N)]
        w=[q for a,q in zip(M,Q) if not a]; run=mx=0
        for a in M: run=run+1 if a else 0; mx=max(mx,run)
        print(m,l,"mute",sum(M)/N,"lies among words",sum(w)/len(w),"longest mute run",mx, "first 12",sum(M[1:13]))
@P_("S5 all things label==record; swapped; mixed queue")
def _():
    import random; R=random.Random(5); bad=0
    b=bed(mind=False); h=b.put("rested"); b.hive["vault_q"][:]=[]; LG._st(b.hive)["sorted"]=0
    ks=sorted(I.ITEMS); 
    for i in range(300):
        b.hive["vault_q"][:]=[]; LG._st(b.hive)["sorted"]=0
        LG.hoard_add(b.hive,[{"k":R.choice(ks),"n":R.choice([1,1,2,3]),"owner":"wA"} for _ in range(3)],"haul")
        b.dev["proc"].update(load=12,acc=0.99,swap=0 if i%3 else 2,tot={}); 
        q=LX.waiting(b.hive); 
        if not q: continue
        it=dict(q[0][1]); exp="kept" if i%3==0 else LX.route_of(it); c0={k:sum(x["n"] for x in b.hive["vault_q"] if x["k"]==k) for k in {it["k"]}}
        b.k.work(b.H,b.hive,b.dev,0.2,b.now+.2); b.H.s.clock.t+=.2
        t=b.dev["proc"]["tot"]; 
        if t.get(exp)!=1: bad+=1; print(it,exp,t)
    print("bad",bad)
@P_("S8 junk more: proc itself, st junk, voice, cur, ans items; first beat bg")
def _():
    for j in ("x",[1],7,None):
        for f in ("bg","work","vals","snap","expo","lamp","take"):
            b=bed(mind=False); h=b.put("rested"); b.run(2); b.dev["proc"]=j
            try:
                k=b.k
                {"bg":lambda:k.bg(b.H,b.hive,b.dev,0,h.nid,h.sm,1.,b.now),"work":lambda:k.work(b.H,b.hive,b.dev,1.,b.now),"vals":lambda:k.vals(b.H,b.hive,b.dev,0,h.n,h.sm),"snap":lambda:k.snap(b.H,b.dev,0,h.n,h.ah),"expo":lambda:k.exposure(b.H,b.hive,b.dev,0,h.n,h.sm),"lamp":lambda:k.lamp(b.H,b.hive,b.dev),"take":lambda:b.act("take",None,0)}[f]()
            except Exception as e: print("RAISE proc=%r"%(j,),f,repr(e)[:90])
    for j in ("x",None,float("nan"),[],1e308,-3):
        for key in ("it","rt","q","salt","swap","jam","on"):
            b=bed(mind=False); h=b.put("rested"); b.run(2); b.dev["st"][key]=j
            try: b.run(3); b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
            except Exception as e: print("RAISE st",key,repr(j),repr(e)[:90])
    for a in ([{"k":"bread"}],[{"k":"bread","w":5,"n":None,"t":None,"who":3}],[{"k":"nope_item","w":[1],"n":1e308,"t":9e9,"o":[1]}],[{"k":"bread","w":"x","o":{"a":1}}]):
        b=bed(mind=True); h=b.put("rested"); b.run(2); b.dev["proc"]["ans"]=a; a[0]["who"]=h.nid if a[0].get("who") else None
        try: b.run(3); b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)
        except Exception as e: print("RAISE ans",a,repr(e)[:90])
    from sentient.core import errors as E
    print("reported",getattr(E,"recent",None) and list(E.recent)[-3:])
@P_("S9 best: early release, second woman, boundary")
def _():
    for pin,hrs in (({"silence":.6,"lie":0.},3),({"silence":.6,"lie":.3},3),({"silence":0.,"lie":.51},3),({"silence":0.,"lie":0.},.3),({"silence":0.,"lie":0.},1)):
        b=bed(mind=False); LG.hoard_add(b.hive,goods(30),"haul"); b.away(); h=b.put("rested"); h.pin(**pin); b.run(hrs*GH,scale=5.)
        if hrs<3: b.H.devices.release(h.n,"session") 
        else: b.run(5)
        print(pin,hrs,(b.hive.get("notes")or{}).get(h.nid),b.dev["proc"].get("gave"))
@P_("S jam and swap st")
def _():
    b=bed(mind=False); b.equip(); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(3)
    r=b.act("wedge"); b.run(2); print(r.ok,r.text,b.dev["st"]); b.do("unjam"); b.run(2); print(b.dev["st"])
    r=b.act("swap"); print("swap",r.ok,r.code,r.text,b.dev["st"].get("swap")); b.dev["proc"]["swap"]=2; b.run(12); print(b.dev["st"])
@P_("S6 names")
def _():
    odd=[k for k in I.ITEMS if any(c in LX.thing_name(k) for c in "()[]_:'") or LX.thing_name(k)!=LX.thing_name(k).strip()]
    print(len(odd),[LX.thing_name(k) for k in odd][:12]); import random; R=random.Random(3)
    for k in R.sample(sorted(I.ITEMS),14): print("  ",LX.said_aloud(LX.NAMING[R.randrange(6)],LX.thing_name(k),LX.town_word("t1",k)),"|",LX.Lexicon and "It has set the %s before her"%LX.thing_name(k))
    f=__import__("collections").Counter(w for k in I.ITEMS if False for w in [])

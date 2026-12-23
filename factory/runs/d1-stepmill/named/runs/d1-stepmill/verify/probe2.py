import sys,os,json,math,traceback
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"probe1.py")).read().split('@sec("1 ')[0]
exec(src)
@sec("A no power, still held")
def _():
    b=ctx().bed(mind=False); s=b.fill("rested"); [h.pin(resist=0.) for h in s]; b.run(5); b.bank(0.0)
    for d in (1,3,6,10,20): 
        b.run(d); held=[h for h in s if h.held]; 
        if not held: print("all gone after",b.now); break
        h=held[0]; v=b.k.vals(b.H,b.hive,b.dev,h.slot,h.n,None); print("held",len(held),"pw",ECO.power_factor(b.hive,b.dev),"c",b.k.place(b.dev,h.slot)["c"],"w",round(b.dev["st"]["w"],3),pick(v,"climb","word","left","segs","still","jam","power","roll")["climb"],v["word"],v["left"],v["segs"],[o[0] for o in b.offers(h.slot)if o[1] is not None])
    # pure hook, power refused
    for h in s:
        if not h.held: continue
@sec("B broken drum word (record held)")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); b.run(2); b.dev["broken"]=True; v=b.k.vals(b.H,b.hive,b.dev,0,h.n,None); print(v["word"],v["gear"])
@sec("C all verbs, before/after energies, end_t, alarm, item; both genders of state")
def _():
    for out in (0,1):
      for v,sl in (("salve",0),("guide",None),("speak",0),("tap",0),("dial",None),("stopstall",0),("crown",0),("free",0),("jam",None),("cover",None),("cams",None),("bolts",None),("cell",None)):
        b=ctx().bed(mind=False).equip(); h=b.put("rested",out=bool(out)); 
        if not out: h.set(strain=.2)
        else: h.sm.setdefault("med",{})["strain"]=.2
        b.run(3) if not out else b.far(3)
        if v in("crown","free"): b.act("stopstall",slot=0)
        if v=="free": b.act("crown",slot=0)
        s0=h.med.get("strain"); end=(h.ah or {}).get("end_t") if h.ah else (h.sm.get("taken") or {}).get("end_t")
        arg=0.6 if v=="dial" else None
        g=b.panel(0).act(v,sl) if v!="dial" else b.panel(0,"machine").raw("dial",None,{"k":"drum","v":0.6})
        print(out,v,g.ok,g.code,(g.text or "")[:90],"strain",s0,"->",h.med.get("strain"),"end same",end==((h.ah or {}).get("end_t") if h.ah else (h.sm.get("taken") or {}).get("end_t")),"held",h.held,"alarm",round(b.hive.get("alarm",0),2),"inv",[x["k"] for x in b.H.s.player.inv.slots if x and ("crown" in x["k"] or "cell" in x["k"])])
@sec("D salve repeated on several women / cap; and unseen strain")
def _():
    b=ctx().bed(mind=False).equip(); h=b.put("rested"); h.set(strain=.3); b.run(1)
    for i in range(5):
        g=b.act("salve",slot=0); print(g.ok,g.code,g.text,round(h.med["strain"],3)); b.wait(61); 
@sec("E crown off by another way on a running stall; ah restarts")
def _():
    b=ctx().bed(mind=False); h=b.put("rested"); b.run(3); h.n.d.pop("crown"); b.run(3); print(b.k.look(b.dev,0), b.snap(h)["sp"]); 
    b=ctx().bed(mind=False); h=b.put("rested",out=True); b.far(3); b.act("stopstall",slot=0); r=b.act("crown",slot=0); print(r.ok,b.k.look(b.dev,0)); r=b.act("free",slot=0); print(r.ok,r.text,"rec crown",(h.rec or {}).get("crown") and "still","inv",[x["k"] for x in b.H.s.player.inv.slots if x])
@sec("F resist 1.0 pulses at 60x, one hour; head pain; fear")
def _():
    for sc in (1,60,200):
        b=ctx().bed(mind=True); h=b.put("rested"); h.pin(resist=1.0); t0=b.now; b.run(400,scale=sc); 
        from collections import Counter
        print(sc,Counter(e[2] for e in b.events),"held",h.held,"energy",h.body.energy if h.n else None,"mem",len(h.memories))
@sec("G two in step, 1h")
def _():
    b=ctx().bed(mind=True); a=b.put("rested"); c=b.put("rested",slot=1); 
    for h in(a,c): h.pin(resist=0.)
    b.run(300,scale=1); from collections import Counter; print(Counter(e[2] for e in b.events), a.memories[-4:] if hasattr(a.memories,"__getitem__") else a.memories)
@sec("H gen 1 hive (kind only gen 2)")
def _():
    print(b"" and 1)
@sec("I give_back: feet pain after let-out")
def _():
    b=ctx().bed(mind=False,others=K.CARE); h=b.put("rested"); h.set(strain=.5); b.run(5); print({p:h.body.parts[p]["pain"] for p in("l_foot","r_foot")}); b.release(h); print("held",h.held,{p:h.body.parts[p]["pain"] for p in("l_foot","r_foot")},"st",b.dev["st"]["stall"],b.dev["st"]["n"])

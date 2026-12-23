from h import *
c=ctx(3)
b=c.bed(); h=b.put("rested",hb=0.14,temp=35.8); b.run(30); print(b.act("warm",0).ok); 
for i in range(4):
    b.run(20); print({k:round(v,3) for k,v in h.n.mind.emotions.items() if k in("gratitude","disgust","hope","anxiety")}, (h.ah.get("cm") or {}).get("warm_line"), h.ah.get("m"), h.snap if 0 else "")
print("events",b.events[-12:])
print("offers held ret:", b.offers(0).get(("ret",0)), [k for k in b.offers(0)])
pn=b.panel(0,"held"); print([k for k in dir(pn) if not k.startswith("_")]); 
for a in ("offers","why","seqs","tile"):
    if hasattr(pn,a): print(a,str(getattr(pn,a))[:900])
print("== far woman: warm/speak on a record")
b=c.bed(mind=False); h=b.put("rested",out=True); b.far(30,10); print({k[0]:type(v).__name__ for k,v in b.offers(0).items()}); print(b.act("clamp",0).ok, b.act("ret",0).ok); b.far(25,5); print(rec(b)["bowl"], b.act("withdraw",0).ok, b.act("free",0).ok, h.held)
print("== minor / man / pregnant / low hb by the entry")
for kw in (dict(age=17.9),dict(sex="m"),dict(hb=0.2),dict(plasma=0.4),dict(hunger=0.6)):
    b=c.bed(mind=False)
    for o in (False,True):
        try: print(kw,o,b.try_put("rested",out=o,**kw))
        except Exception as e: print(kw,o,"EXC",repr(e)[:100])

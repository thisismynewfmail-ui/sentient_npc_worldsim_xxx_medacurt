from h import *
print("== heart hysteresis by the machine's own tick: 135 five s, then 126 for 90 s")
for v in (None,"clamp"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
    if v: print(b.act("clamp",0).ok)
    for i in range(95):
        h.body.hr=135.0 if i<5 else 126.0; h.body.consciousness=1.0
        b.k.tick(b.H,b.hive,b.dev,0,h.n,h.ah,1.0,b.now)
    r=rec(b); print(v,"bowl",r["bowl"],"stop",r["stop"],"hr_s",r["hr_s"],"loss %.3f"%loss(h,b))
print("== struggle and the rings")
for t in (0.0,1.0):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(60); ml0=rec(b)["ml"]
    for i in range(50):
        h.ah["tense"]=t; b.k.tick(b.H,b.hive,b.dev,0,h.n,h.ah,1.0,b.now+i)
    v=b.panel(0,"held").vals
    print("tense",b.k.tense(h.ah),"ml in 50 s",round(rec(b)["ml"]-ml0,1),"st.sp",b.dev["st"]["sp"],"proc.sp",b.dev["proc"]["sp"],"panel draw",v.get("draw"), v.get("r3"))
print("== clamped/unclamped at 60x and 200x for 600 clock s")
for name,kw in (("con",dict(consciousness=0.5)),("loss",dict(blood_loss=0.2)),("soft",dict(blood_loss=0.37))):
  for v in (None,"clamp"):
    for sc in (60.0,200.0):
      c=ctx(4); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
      if v: b.act("clamp",0)
      h.set(**kw); w=[]
      b.run(4*sc,scale=sc,until=lambda _:w.append((round(rec(b)["bowl"]) if h.held else "free",round(loss(h,b),3))) and False); print(name,v,sc,w)
print("== clamp, save/restore of the device, then stop in the far world")
for v in (None,"clamp"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
    if v: b.act("clamp",0)
    b.dev["proc"]=json.loads(json.dumps(b.dev["proc"])); b.dev["proc"]["s"][0].pop("stop",None); b.leave(h)
    e=(h.sm.get("taken") or {}).get("end_t"); b.far(100,1); print(v,"end",e,rec(b)["bowl"],rec(b)["stop"],round(loss(h,b),4)); b.far(400,4); print("  later held",h.held,round(loss(h,b),4))
print("== clamp while waiting / dark, power back: is she ever kept longer or worse?")
for mode in ("dark","wait"):
  for v in (None,"clamp"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
    if mode=="dark": b.dev["proc"]["stopped"]=True; b.dev["st"]["on"]=False; b.run(8)
    if v: b.act("clamp",0)
    if mode=="dark": b.dev["proc"].pop("stopped",None); b.dev["st"].pop("on",None)
    b.run(20); mid=(round(rec(b)["bowl"]),round(loss(h,b),3)); n=0
    while h.held and n<400: b.run(2); n+=2
    print(mode,v,"mid",mid,"left after",n,"hb",h.med.get("hb"),"loss",loss(h,b))

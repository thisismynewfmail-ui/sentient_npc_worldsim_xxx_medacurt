from h import *
print("== A heart hysteresis: 135 for 5 s, then 126 held; clamp or not")
for v in (None,"clamp"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
    if v: print(b.act("clamp",0).ok)
    h.pin(hr=135.0); b.run(5); h.pin(hr=126.0); w=[]
    for i in range(12):
        b.run(10); w.append((round(rec(b)["bowl"]),round(rec(b)["hr_s"]),rec(b)["stop"]) if h.held else "free")
    print(v,w,"loss",round(loss(h,b),3),"end-now",round((h.ah or {}).get("end_t",0)-b.now,1) if h.held else None)
print("== B struggle: ring speed and the panel's draw with tense 0/1")
for t in (0.0,1.0):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(60)
    ml0=rec(b)["ml"]
    def u(_):
        if h.held: h.ah.setdefault("will",{})["tense"]=t
        return False
    b.run(50,until=u); v=b.panel(0,"held").vals
    print("tense",KS.will(h.ah,"tense",.1),"ml in 50 s",round(rec(b)["ml"]-ml0,1),"st.sp",b.dev["st"]["sp"],"panel draw",v.get("draw"))
print("== C clamp while dark, then power back; each stop; every scale")
for name,kw in (("con",dict(consciousness=0.5)),("loss",dict(blood_loss=0.2)),("hr",dict(hr=140.0)),("soft",dict(blood_loss=0.37))):
  for v in (None,"clamp","dial+clamp"):
    for sc in (1.0,60.0,200.0):
      c=ctx(4); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
      if v and "dial" in v: b.act("dial",0,["gov",0.5])
      if v: b.act("clamp",0)
      (h.set if name!="hr" else h.pin)(**kw); b.run(90 if name=="hr" else 30,scale=sc)
      print(name,v,sc,"held",h.held,"bowl",round(rec(b)["bowl"],1) if h.held else 0,"stop",rec(b)["stop"],"loss",round(loss(h,b),3))
print("== D junk 2")
for junk in ({"s":[{"who":"x","flow":"no","bowl":"z"}]},{"s":[{"stop":5,"who":None}]},{"s":[{"cap":-5,"ml":True}]},{"s":"abc"},{"s":(1,2)},{"pend":float("inf")},{"pend":None,"t":None,"sp":None,"halt_t":"a","rack_t":[]},None):
  for out in (0,1):
    c=ctx(); b=c.bed(mind=False); h=b.put("rested",out=bool(out)); (b.far(20,20) if out else b.run(20)); 
    if junk is None: b.dev["proc"]=None
    else:
        j=copy.deepcopy(junk)
        if isinstance(j.get("s"),list) and isinstance(j["s"][0],dict) and j["s"][0].get("who")=="x": j["s"][0]["who"]=rec(b)["who"]
        b.dev["proc"].update(j)
    n0=len(errors.recent()) if hasattr(errors,"recent") else 0
    try:
        (b.far(60,10) if out else b.run(60)); b.panel(0,"held").vals; ok="ok"
        print(out,str(junk)[:60],ok,"ml",rec(b)["ml"],"bowl",rec(b)["bowl"],"st",b.dev["st"],"tray",b.dev.get("tray"))
    except Exception as e: print(out,junk,repr(e))
print("== E flask verb loot count vs take, hidden; bank")
c=ctx(); b=c.bed(mind=False); h=b.put("rested"); b.tray("haem",2.4); print(b.act("flask").ok, b.eco.get("stat",{}).get("looted") if "stat" in b.eco else None, b.dev["tray"], b.dev["st"]["fl"])

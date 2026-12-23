from h import *
GH=50.0
print("== bg: 1 step vs many, varied start")
worst=0
for l0 in (0.0,0.05,0.09,0.105,0.115):
  for hb0 in (0.0,0.15,0.23):
    for secs in (40,100,200,500,1200):
      res=[]
      for st in (1,int(secs)):
        c=ctx(); b=c.bed(mind=False); h=b.put("rested",out=True,hb=hb0)
        h.med["bl"]=l0; h.med["bl_t"]=b.now; h.med["bmax"]=3080.0
        w=[]
        for i in range(st):
            b.far(secs/st,1); w.append(DC.blood_now(h.med,b.now) or 0)
        r=rec(b); res.append((round(h.med["hb"],3),round(w[-1],3),round(r["ml"],1),round(r["bowl"],1),r["stop"],round(max(w),3),(h.sm.get("taken") or {}).get("end_t")))
      a,z=res
      d=max(abs(a[0]-z[0]),abs(a[1]-z[1]),abs(a[2]-z[2])/290,abs(a[3]-z[3])/250)
      if d>0.02 or a[4]!=z[4]: print("l0 %.3f hb0 %.2f secs %d  one %s many %s"%(l0,hb0,secs,a,z))
print("== junk records heal")
for junk in ({"s":None},{"s":[]},{"s":["x"]},{"s":[None]},{"s":{"a":1}},{"s":[{"who":"w0","ml":"NaN","bowl":float("nan"),"cap":None,"flow":True}]},{"pend":"x","sp":float("nan"),"t":"q"},{"s":[{"who":"w0","ml":0,"bowl":1e9,"cap":1e9,"flow":True}]}):
  for out in (0,1):
    c=ctx(); b=c.bed(mind=False); h=b.put("rested",out=bool(out)); 
    (b.far(20,20) if out else b.run(20))
    b.dev["proc"].update(copy.deepcopy(junk)); 
    before=len(getattr(errors,'seen',{}) or {})
    try:
        (b.far(60,10) if out else b.run(60)); p=b.panel(0,"held").vals; ok="ok"
    except Exception as e: ok=repr(e)
    r=b.dev["proc"].get("s"); print(out,str(junk)[:70],ok,"ml",rec(b)["ml"],"bowl",rec(b)["bowl"],"loss",loss(h,b),"rate st",b.dev["st"])
print("== junk panel")
c=ctx(); b=c.bed(mind=False); h=b.put("rested"); b.run(30)
for a,arg in (("dial",["gov",float("nan")]),("dial",["gov",2.0]),("dial",["gov","x"]),("dial",None),("dial",["gov",-5]),("dial",["zz",0.5]),("restart",None),("unjam",None),("collect",None),("rebalance",None),("nope",None),("flask",{"n":99}),("free",None),("withdraw",None),("speak","rm -rf"),("unseat",[9,9]),("unseat",float("inf"))):
    for sl in (0,None,5,-1,"0"):
        r0=copy.deepcopy(b.dev["proc"]); 
        try: r=b.act(a,sl,arg)
        except Exception as e: print("EXC",a,arg,sl,repr(e)); continue
        if r.ok: print("OK?!",a,arg,sl)
print("still", rec(b), h.held)

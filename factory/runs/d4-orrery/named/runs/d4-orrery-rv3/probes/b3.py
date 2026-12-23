from h import *
print("== out of the world with her fight, ledger and clamp")
for out in (False,True):
  for state in ("run","clamp","stop","wait","dark"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested",out=out); b.run(30)
    if state=="clamp": b.act("clamp",0)
    if state=="stop": b.k.place(b.dev,0,h.nid)["ml"]=290.0; b.run(1)
    if state=="dark": b.dev["proc"]["stopped"]=True
    s0=b.used("salt"); H0=b.line("heat") if hasattr(b,"line") else 0
    occ=ECO.occ_of(b.H,b.dev).get(b.dev["id"]) or []
    if state=="wait" and not out:
        s=b.k.place(b.dev,0,h.nid); s["wait"]=True
    print(out,state,"units",b.k.eco_units(b.hive,b.dev,"salt",occ),"made",ECO.made(b.H,b.hive,b.dev,"haem",1.0),end=" ")
    b.run(50); print("salt",round(b.used("salt")-s0,5),"held",h.held)

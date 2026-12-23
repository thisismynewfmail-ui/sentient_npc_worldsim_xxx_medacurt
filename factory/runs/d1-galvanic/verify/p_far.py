import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
for way in ("freed","transfer","rescued"):
  for out in (False,True):
    c=Ctx("galvanic",seed=7); b=c.bed(mind=False); w=b.fill("rested",out=out)
    for x in w: x.set(strain=0.0,energy=0.95,grade={"stamina":1.0})
    if out: b.far(400,steps=4)
    else: b.run(400)
    x=w[2]; away=b.dev["proc"]["s"][2].get("away_h") if out else None
    en=(x.body.energy if x.body is not None else None)
    try: b.let_out(x,way)
    except Exception as e: print("let_out",type(e).__name__,e)
    r=x.rec or {}; bd=(r.get("body") or {}) if isinstance(r,dict) else {}
    print(way,"out" if out else "near","away_h",away,"energy before release",en,"record energy",bd.get("energy"),"body",getattr(x.body,"energy",None),"strain",x.med.get("strain"),"held",x.held)

import sys, os
sys.path.insert(0, os.getcwd()+"/tests"); sys.path.insert(0, os.getcwd())
import test_hollow_kind as TK
from sentient.hollow import alarm as AL, dev_orchard as O
ctx=TK.Run("orchard",9,False).ctx("OWN")
print("hidden fn", AL.hidden.__doc__)
for hid in (False,True):
    AL_h=AL.hidden
    if hid: AL.hidden=lambda *a,**k: True
    bed=ctx.bed(mind=False); w=bed.put("drained"); bed.run(5); s0=bed.hive.get("alarm")
    bed.release(w); print("hidden",hid,"alarm",bed.hive.get("alarm"),"stats",bed.hive.get("stats"))
    AL.hidden=AL_h
# junk messages
from sentient.hollow import panel as P
import copy, json
bed=ctx.bed(mind=False); w=bed.put("drained"); bed.run(5); bad=0
pn=bed.panel(w.slot)
a=bed.state()
import random
rng=random.Random(4)
vals=[None,float("nan"),float("inf"),-1,10**9,"x",[],{}, [[1]],True,"drip_flask",{"a":1}]
acts=["full","transfuse","pour","easeout","free","fly","restart","close\x00",None,5,"dial","override","salt","dripflask","unjam","refill"]
conn=pn.conn if hasattr(pn,"conn") else None
errs=TK.errs()
for i in range(1500):
    m={"t":"hdev_act","pos":rng.choice([list(bed.dev["a"]),[0,0,0],None,"x"]),"a":rng.choice(acts),"slot":rng.choice([-1,3,6,99,"0",None,float("nan")]),"arg":rng.choice(vals),"rid":i}
    if m["a"] in ("salt","dripflask","override"): m["slot"]=99; m["arg"]={"z":1}; m["pos"]=[0,0,0]
    try: P.on_message(bed.D, conn, m)
    except Exception as x: bad+=1; print(repr(x)[:200])
print("junk raised",bad,"new errs",TK.new_in(TK.errs(),errs),"diff",bed.diff(a))

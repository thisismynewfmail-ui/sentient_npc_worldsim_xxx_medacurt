import sys, os, random
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P, growth as GR, dev_mindseye as M
def ctx(seed=5): return K.Ctx("mindseye", seed)
print("## what the panel tells, over time")
b=ctx().bed(mind=False,others=("loom",)); w=b.put("rested"); b.eco["study"]["designs_p"]=0.3; b.run(3)
for i in range(4):
    v=b.k.vals(b.H,b.hive,b.dev,0,w.n,None); print({k:v[k] for k in("what","stage","pace","done_in","slab","doing","rate","tool","worth","hoard","hist","queue")}); 
    if i==0: b.act("dial",arg={"id":"glare","v":0.4}); 
    if i==1: b.act("rest")
    if i==2: b.act("smear")
    b.run(10)
print("dial after", b.dev["p"])
print("## 'what' stale: planned upgrade after the drawing began")
print("before",b.dev["proc"]["what"]); up=b.other("loom"); b.eco["growth"].setdefault("up",[]).append({"dev":up["id"],"kind":"loom","t":b.now,"by":"a1"}); b.run(30); print("after",b.dev["proc"]["what"], "next", b.k._next(b.hive))
print("## log lines"); print([x for x in (b.dev.get("log") or [])][-8:])
print("## end of session far: ache after; exits; pain falls to?")
b=ctx().bed(mind=False); w=b.put("rested"); b.leave(w); b.run(20); print("far",b.dev["proc"]["s"]); b.let_out(w); b.come(w); print("came back after a far release, head pain",w.n and w.body.parts["head"]["pain"])
print("## near: release pain before/after")
b=ctx().bed(mind=False); w=b.put("rested"); b.run(GH); a=w.body.parts["head"]["pain"]; b.release(w); print(a,w.body.parts["head"]["pain"],w.held,b.dev["proc"].get("s"))
print("## cool x3"); b=ctx().bed(mind=False); w=b.put("rested"); b.run(2*GH)
for i in range(4): r=b.act("cool",slot=0); print(r.ok,r.text,w.body.parts["head"]["pain"]); b.run(3)
print("## cool then loads: b.run ->", w.body.parts["head"]["pain"])
print("## preexisting head pain .3 (hurt before), rest"); b=ctx().bed(mind=False); w=b.woman("rested"); w.body.parts["head"]["pain"]=0.5; b.try_put(w); b.run(GH); print(w.body.parts["head"]["pain"], b.dev["proc"]["s"], b.k.vals(b.H,b.hive,b.dev,0,w.n,None)["head"])

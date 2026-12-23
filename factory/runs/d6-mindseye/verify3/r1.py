import sys, os, random, json
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import panel as P, devices as DV
def ctx(s=5): return K.Ctx("mindseye", s)
HP=lambda w: w.body.parts["head"]["pain"]
total=lambda b: b.eco["study"]["designs_p"]+b.tray("designs")
print("## A scarce hoard, no shelf: drawn vs tools")
for hoard in (0.0,0.003,0.05,0.3):
  for beat in (None,20.0,120.0):
    b=ctx().bed(mind=False); b.run(2); b.eco["stock"]["tools"]=hoard; b.line("torque",0.0)
    if beat: b.put("rested",out=True)
    else: b.put("rested").pin(energy=.95)
    d0=total(b); 
    if beat:
        for _ in range(int(2.5*GH/beat)): b.run(beat,scale=beat,step=beat,every=beat)
    else: b.run(2.5*GH)
    print(hoard,beat,"drawn",round(total(b)-d0,5),"stock left",b.eco["stock"]["tools"],"used",round(b.used("tools"),5),"ref",b.dev["proc"].get("ref"),"shelf",b.dev["proc"].get("shelf"))
print("## B debt on tools stands")
b=ctx().bed(mind=False); w=b.put("rested"); b.eco["debt"]["tools"]=1.0; d0,s0=total(b),b.eco["stock"]["tools"]; b.run(GH); print("drawn",total(b)-d0,"stock",s0,"->",b.eco["stock"]["tools"],"debt",b.eco["debt"].get("tools"))
print("## C new woman after a spent one, near and far: draws at once?")
for out in (False,True):
    b=ctx().bed(mind=False); b.line("torque",0.0); w=b.put("rested"); b.eco["study"]["designs_p"]=1.0; b.dev["tray"]={"designs":1.0}; b.run(2.3); r=b.act("slate"); b.run(3)
    print("spent",b.dev["proc"].get("spent"),r.ok); b.run(w.ah["end_t"]-b.now+40); print("held",w.held,"proc",{k:b.dev["proc"].get(k) for k in("s","spent","works")})
    if w.held: continue
    b.eco["study"]["designs_p"]=0.2; d0=total(b); w2=b.put("rested",out=out)
    b.run(0.5*GH) if not out else b.far(0.5*GH,10); print("out",out,"new one drew",round(total(b)-d0,4),b.dev["proc"]["s"])
print("## D root then hive restart in the same session, and past the end")
b=ctx().bed(mind=False); w=b.put("rested"); b.run(30.37); t=b.twin(); r=b.act("root"); b.run(20); print(r.ok,b.do("restart")); 
tw=next(iter(t.women.values())); t.run(20); worst=0
while w.held and tw.held and b.now<w.ah["end_t"]+20: b.run(5.1); t.run(5.1); worst=max(worst,HP(w)-HP(tw))
print("worst over twin",round(worst,4))
print("## E junk")
for junk in ({"ref":"x"},{"ref":float("nan")},{"ref":-3},{"ref":[1]},{"spent":"a"},{"s":[{"till":"x","free_t":float("inf")}]}):
    b=ctx().bed(mind=False); w=b.put("rested"); b.run(2); b.dev["proc"].update(junk); d0,u=total(b),b.used("tools"); b.run(GH/2); print(junk,"drew",round(total(b)-d0,4),"used",round(b.used("tools")-u,4))

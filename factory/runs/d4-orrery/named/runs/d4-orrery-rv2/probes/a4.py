from h import *
print("== how long the couch stands upright (st.tilt 0) with her in it")
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); b.act("clamp",0); b.act("ret",0); n=0; w=0
while h.held and n<400:
    b.run(1); n+=1; w+= b.dev["st"]["tilt"]==0.0
print("after clamp+ret she lies",n,"s, upright",w)
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); b.act("clamp",0); b.act("ret",0); b.run(22); print(b.act("weight").ok); print(b.dev["st"])
print("== own checks catch the old halt? (mutation)")
O=b.k.__class__; old=O.halt
def bad(s,why):
    if s["flow"]: s["flow"],s["stop"]=False,why
import kinds.orrery as KO
O.halt=staticmethod(bad); c=ctx(3); r=KO.checks(c); print([x[1][:110] for x in r if not x[0]]); O.halt=staticmethod(old)
c=ctx(3); r=KO.checks(c); print("unmutated:",len(r),[x[1][:110] for x in r if not x[0]])
print("== flask taken: st.fl steps", )

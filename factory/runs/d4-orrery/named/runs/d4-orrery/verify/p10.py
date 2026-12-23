from h import *
for pre in (0,30):
  for n in (1,2,5,245):
    c=ctx(1); b=c.bed(mind=False)
    if pre: b.far(pre,pre)
    h=b.put("rested",out=True); b.far(245.0,n); r=rec(b)
    print("idle before %d s, 245 s in %d steps: sp %.3f st.sp %s ml %.1f bowl %.1f tilt %s proc.t %s"%(pre,n,b.dev["proc"].get("sp"),b.dev["st"]["sp"],r["ml"],r["bowl"],b.dev["st"]["tilt"],b.dev["proc"].get("t")))

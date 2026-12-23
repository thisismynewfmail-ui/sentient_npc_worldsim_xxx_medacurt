from h import *
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(60); b.act("clamp",0); m=rec(b)["ml"]; b.run(5)
print("clamped",rec(b)["flow"],m,"loss",round(loss(h,b),3)); b.dev["proc"]={}; b.run(30); r=rec(b); print("record lost: flow",r["flow"],"clamp",r["clamp"],"ml",r["ml"],"bowl",r["bowl"],"loss",round(loss(h,b),3))

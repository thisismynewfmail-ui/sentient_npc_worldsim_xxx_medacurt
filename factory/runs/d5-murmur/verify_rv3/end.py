import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from sentient.hollow import economy as E
c=K.Ctx("murmur",5)
def snap(b,h): return (round(h.med["hoarse"],4),b.dev["st"]["ph"],round(b.dev["proc"].get("spoken",0),1),b.dev["proc"]["s"][0].get("on"))
print("== past her session's end, near and far, 24 s")
for every in (1.,8.,24.):
  for out in (False,True):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=out)
    if not out: h.ah.update(hope=.1,silence=.1)
    b.run(10,every=1.)
    if out: h.sm["taken"]["end_t"]=b.now
    else: h.ah["end_t"]=b.now
    a=snap(b,h); b.run(24.,every=every); 
    v=b.panel(0,"held").vals if h.held else {}
    print("step",every,"far " if out else "near",a,"->",snap(b,h),"held",h.held,"st",b.dev["st"],"whose",v.get("whose"),"rate",(v.get("cost") or {}).get("rate"),[e["text"] for e in (b.D.logs.get(b.dev["id"]) or [])][-2:])
print("== the end inside one step of 40 s (end 10 s in)")
for out in (False,True):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=out)
    if not out: h.ah.update(hope=.1,silence=.1)
    b.run(4,every=1.)
    if out: h.sm["taken"]["end_t"]=b.now+10
    else: h.ah["end_t"]=b.now+10
    a=snap(b,h); b.run(24.,every=24. if out else 1.); print("far " if out else "near",a,"->",snap(b,h))
print("== failing, far, with a second far Conduit well: ambient; then healed")
b=c.bed(mind=False,near=False); h=b.put("rested",out=True); d2=b.device("murmur"); h2=b.put("rested",dev=d2,out=True)
b.run(10,every=2.); h.sm["failing"]={"v":"water","t":b.now}; b.run(20,every=2.)
print([r.get("murmur") for r in b.hive["eco"]["amb"]] if isinstance(b.hive["eco"].get("amb"),list) else b.hive["eco"].get("amb"), b.dev["st"], d2["st"])
print("== worn far, long steps: hoarse from 0.55, 200 s")
for ev in (1.,20.,200.):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=True); b.run(2,every=1.); h.sm["taken"]["end_t"]=b.now+1e4; h.med["hoarse"]=.55; b.hive["eco"]["line"]["calm"]=[0.]*3
    b.run(200,every=ev); print(ev,snap(b,h),b.dev["st"],round(b.dev["proc"].get("restless",0),2),(b.hive.get("notes") or {}).get(h.nid),h.held)
print("== saved record without the new key `end`, and a restored one")
import json
b=c.bed(mind=False); h=b.put("rested"); b.run(20); b.dev["proc"]["s"][0].pop("end"); b.dev["st"].pop("say",None); b.dev["proc"]=json.loads(json.dumps(b.dev["proc"])); b.run(3); print(b.dev["proc"],b.dev["st"],b.panel(0,"held").vals["whose"])

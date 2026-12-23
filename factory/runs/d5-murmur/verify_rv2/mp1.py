import sys,os,copy; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from sentient.hollow import dev_murmur as M, economy as E, ambient as AMB
c=K.Ctx("murmur",5)
print("== at her stops: hoarse 0.6, near/far, calm/say/panel/restless")
for out in (False,True):
    b=c.bed(mind=False,near=not out); h=b.put("rested",out=out)
    if not out: h.ah.update(hope=0.,silence=0.)
    b.run(5); h.med["hoarse"]=0.6; ph=b.dev["st"]["ph"]
    b.run(130,every=2.)
    v=b.panel(0,"held").vals
    print("far" if out else "near","held",h.held,"calm",[round(b.line("calm",deck=d),3) for d in (1,2,3)],"st",b.dev["st"],"ph0",ph,"cost",v.get("cost"),"load",v.get("load"),v.get("whose"),v.get("word"),"restless",b.dev["proc"]["restless"],"hoarse",h.med["hoarse"],"notes",(b.hive.get("notes") or {}).get(h.nid),"ease",(h.ah or {}).get("ease"))
print("== reseated far, same woman")
b=c.bed(mind=False,near=False); h=b.put("rested",out=True); b.run(20,every=5.)
print(b.dev["proc"]["s"][0]); b.let_out(h,"freed"); print("after",b.dev["proc"]["s"][0])
print("== far failing: wear?")
b=c.bed(mind=False,near=False); h=b.put("rested",out=True); b.run(10,every=5.); a=(h.med["hoarse"],b.dev["st"]["ph"]); h.sm["failing"]="blood"; b.run(50,every=5.)
print(a,(h.med["hoarse"],b.dev["st"]["ph"]),b.dev["st"],"calm",b.line("calm",deck=1), h.sm.get("failing"))
print("== near steps 20/40/60/120, calm 0, script")
for ev in (1.,20.,40.,60.,90.,120.):
    b=c.bed(mind=False,near=False); b.hive["eco"]["line"]["calm"]=[0.]*3; h=b.put("rested"); h.ah.update(hope=.1,silence=.1); b.run(145,every=ev,scale=ev); print(ev,round(b.dev["proc"]["restless"],2),(b.hive.get("notes") or {}).get(h.nid))
print("== save/restore: load the place without who/t0 mid session")
import json
b=c.bed(mind=False); h=b.put("rested"); h.ah.update(hope=0.,silence=0.); b.run(30); b.act("rest"); b.run(3); b.dev.update(json.loads(json.dumps({k:b.dev[k] for k in ("proc","st")}))); b.run(60); print(b.dev["proc"],b.dev["st"])
for k in ("who","t0"): b.dev["proc"]["s"][0].pop(k,None)
b.run(5); print(b.dev["proc"]["s"][0])
print("== half power / silent quarter: st.say vs voice")
for s in (0.,.1,.5,.9,.96,1.):
    b=c.bed(mind=False); h=b.put("rested"); h.ah.update(hope=0.,silence=s); b.run(3); v=b.panel(0,"held").vals; print(s,b.dev["st"]["say"],v["whose"],v["cost"]["rate"],b.rate())

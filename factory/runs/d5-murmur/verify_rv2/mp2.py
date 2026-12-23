import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from sentient.hollow import dev_murmur as M, economy as E
c=K.Ctx("murmur",5)
print("== let be (failing) out of the world: wear, phrases, blame, listeners")
for fail in (False,True):
    b=c.bed(mind=False,near=False); h=b.put("rested",out=True); o=b.put("rested",dev=b.device("frame",deck=1),out=True); o.sm["soc"]={"h":.4}
    b.run(5)
    if fail: h.sm["failing"]={"v":"blood","t":b.now}
    a=(round(h.med["hoarse"],3),b.dev["st"]["ph"]); b.run(140,every=5.)
    v=b.panel(0,"held").vals
    print("failing" if fail else "well   ",a,"->",(round(h.med["hoarse"],3),b.dev["st"]["ph"]),"st",b.dev["st"],"whose",v["whose"],"cost",v["cost"],"calm",[round(b.line("calm",deck=d),3) for d in (1,2,3)],"restless",round(b.dev["proc"].get("restless",0),2),"notes",(b.hive.get("notes") or {}).get(h.nid),"held",h.held,"ask",(b.hive["eco"].get("cantor") or {}).get("ask"),"listener",o.sm["soc"], "log",[e["text"] for e in (b.D.logs.get(b.dev["id"]) or [])][-3:])
print("== in the world eased the same time")
b=c.bed(mind=False,near=False); h=b.put("rested"); h.ah.update(hope=.1,silence=.1); b.run(5); h.ah["ease"]="blood"; a=(h.med["hoarse"],b.dev["st"]["ph"])
for i in range(28):
    h.ah["ease"]="blood"; h.n.d["failing"]=h.n.d.get("failing") or {"v":"blood","t":b.now}; b.run(5)
print(a,(h.med["hoarse"],b.dev["st"]["ph"]),b.dev["st"],h.ah and h.ah.get("ease"),round(b.dev["proc"].get("restless",0),2))

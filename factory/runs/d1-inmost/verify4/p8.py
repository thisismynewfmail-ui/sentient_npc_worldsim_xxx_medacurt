import sys,os; R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import tests.kinds as K, math
from sentient.hollow import economy as ECO
# natural growth: does the tray ever hold more than one, and a value between 1-1e-9 and 1? does a second woman-day tap work with real clock?
b=K.Ctx("inmost",9).bed(mind=False); b.put("rested"); ECO._set_lumen(b.hive,50); mx=0; seen=[]
for i in range(16):
    b.run(3600,scale=40); t=b.dev["tray"].get("lumen",0); mx=max(mx,t); seen.append((round(t,4),b.tile()["st"]["cell"]))
print("natural",mx,seen)
d=b.act("tap"); print(d,b.dev["tray"],b.tile()["st"]["cell"], d.text)
import json; s=json.loads(json.dumps(b.dev)); print("saved tray",s["tray"],s["proc"].get("tap_t"))
print("tags",[t for t in (b.hive["eco"].get("tags") or [])][-3:])
print("looted",{k:v for k,v in (b.hive["eco"].get("stat") or b.hive["eco"].get("stats") or {}).items() if "loot" in str(k)})
# collected by a drone between offer and act: socket empty -> battery
b.dev["proc"].pop("tap_t"); print("empty",b.act("tap").text)

import sys,os,json
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P
from sentient.hollow import captive_mind as CM
from sentient.hollow.klines import ignition as KL
b=K.Ctx("ignition",777).bed(); h=b.put("calm",slot=0)
idx=b.H.s.npcs.index; idx["hub"]={"id":"hub","name":"Tom Reed","first":"Tom","sex":"m","age":35,"alive":True}
h.n.d["family"]["spouse"]="hub"; k=CM._kin(b.H,h.n); print("closest",k)
print(KL.LINES["ignition.endure"][4][1].format(kin=k[1]))
# save & reload mid-session
b.run(30); b.leave(h); s=json.loads(json.dumps(b.dev)); print("roundtrip equal",s==b.dev); b.dev.clear(); b.dev.update(s); b.come(h); b.run(5); print("held",h.held,round(h.med["strain"],4),b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["field"])
# one game-day step out of the world vs capped session
b=K.Ctx("ignition",777).bed(mind=False); hs=b.fill("rested",out=True); b.far(1200); print("a day out:",[(x.held,round(x.sm["med"].get("strain",0),3)) for x in hs])
# inner ring broken: whose bolt
b=K.Ctx("ignition",777).bed(mind=False); inner=b.dev; outer=json.loads(json.dumps(inner)); x,y,z=[int(sum(c[i] for c in inner["sc"])/4) for i in range(3)]
outer.update(id=inner["id"]+"b",var="outer",a=[x-4,y,z],occ=[None]*4,proc={},sc=[[x+a,y,z+c,0] for a,c in((-4,0),(4,0),(0,-4),(0,4))]); b.hive["devices"][outer["id"]]=outer
inner["broken"]=True; b.free("charge"); b.eco["line"]["charge"]=1.0; b.k.work(b.H,b.hive,outer,1,b.now); ECO.draw_line(b.hive,"charge",.6); b.k.work(b.H,b.hive,outer,1,b.now+1); print("inner broken: bolts",[m for m in b.fx("hollow_arc")])

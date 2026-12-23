import os,sys,json,random
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
import kinds as K
from sentient.core import errors
from sentient.hollow import background as BG
ctx=K.Ctx("lavage",9); k=ctx.k
print("== released mid-beat, floor not yet worked")
b=ctx.bed(mind=False,near=False); o=b.put("rested",out=True,hygiene=.3); b.run(1); b.H.s.clock.t+=20
b.D.release_record(o.nid,"rescue"); print("walked 21 s (10 m): owed", b.dev["proc"].get("owe"), "w", b.dev["proc"].get("w"))
b=ctx.bed(mind=False,near=False); o=b.put("rested",out=True,hygiene=.3); b.H.s.clock.t+=20
b.D.release_record(o.nid,"rescue"); print("never worked: owed", b.dev["proc"].get("owe"))
print("== 100 passes owed, saved and loaded, then paid")
b=ctx.bed(mind=False,near=False); hs=[]
for r in range(25):
    f=[b.put("rested",out=True,hygiene=.3) for _ in range(4)]; b.far(80); hs+=f
    for x in f:
        if x.held: b.D.release_record(x.nid,"bound")
    
print("owed now",len(b.dev["proc"].get("owe") or {}))
b.dev["proc"]=json.loads(json.dumps(b.dev["proc"]))
for _ in range(80): b.far(20); BG.io_step(b.H,b.hive,b.now)
hy=[round(x.rec["body"]["hygiene"],2) for x in hs]; print("records min/max",min(hy),max(hy),"owe",b.dev["proc"].get("owe"))
print("== paid once only: far pass, half seen near")
b=ctx.bed(mind=False,near=False); o=b.put("rested",out=True,hygiene=.3); b.far(20); b.come(o); b.run(60); print("hyg",round(o.n.body.hygiene,3) if o.n else None, "held",o.held,"owe",b.dev["proc"].get("owe"))
print("== halted by hand, then restarted: washed + done?")
b=ctx.bed(); h=b.put("rested",hygiene=.3); b.run(10); b.act("halt"); b.run(3); b.k.restart(b.H,b.hive,b.dev,"hive"); b.run(60); print("held",h.held,"events",sorted(set(b.words())),"hyg",round(h.body.hygiene,2))
print("== power out mid pass"); b=ctx.bed(); h=b.put("rested",hygiene=.3); b.run(10)
print("errors",errors.counts())

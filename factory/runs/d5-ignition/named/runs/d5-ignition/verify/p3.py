import sys,os,json,traceback
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P
def ctx(s=777): return K.Ctx("ignition",s)
b=ctx().bed(mind=False); h=b.put("calm",slot=1)
try: b.act("free",slot=[1])
except Exception: print(traceback.format_exc()[-700:])
print("== hidden/creative player: alarms, notes after each verb")
for cr in (False,True):
  for v,s in (("ground",1),("slip",None),("chain1",None),("override",1)):
    b=ctx().bed(mind=False); hs=b.fill("calm"); b.run(5)
    pl=b.H.s.player; pl.creative=cr; pl.gamemode="creative" if cr else "survival"
    a0=b.hive.get("alarm"),b.hive.get("found"),len(b.hive.get("notes") or {}); r=b.act(v,slot=s); b.run(3)
    print(cr,v,r.ok if hasattr(r,"ok") else r,a0,(b.hive.get("alarm"),b.hive.get("found"),len(b.hive.get("notes") or {})), b.dev.get("p_low"),{k:v for k,v in b.dev.items() if k in("fault","tamper","hid","p")})
print("== launch plan display")
b=ctx().bed(mind=False); b.fill("calm"); b.hive.setdefault("known",{})["t9"]={"name":"Oxley","x":1,"z":1}
b.eco.setdefault("missions_v2",{})["launch_plan"]={"t":b.now+100,"town":"t9"}
v=b.k.vals(b.H,b.hive,b.dev,0,None,None); print({k:v[k] for k in("town","when","enough")})
print("== spark with a hot heart, and gap")
b=ctx().bed(mind=False); hs=b.fill("calm"); b.free("charge"); b.free("bank"); L=b.eco["line"]; L["charge"]=1.0; b.run(2)
pw=b.eco["power"]; pw["failed"][2]=True; pw["bank"][2]=0.0; pw["band"][2]="failed"
hs[0].body.hr=150; w=b.unit("wright")
print("hot:",b.k.spark(b.H,b.hive,b.dev,by=w,now=b.now), L["charge"]); hs[0].body.hr=80
print("cool:",b.k.spark(b.H,b.hive,b.dev,by=w,now=b.now), L["charge"]); 
pw["failed"][1]=True; L["charge"]=1.0; print("gap:",b.k.spark(b.H,b.hive,b.dev,by=w,now=b.now+10)); print(len(b.fx("hollow_arc"))); b.run(5); print("no second bolt",len(b.fx("hollow_arc")))
print("== gallery's own deck dark; can its spark light it? running deck1 failed")
b=ctx().bed(mind=False); hs=b.fill("calm"); b.free("charge"); b.free("bank"); L=b.eco["line"]; L["charge"]=1.0
pw=b.eco["power"]; pw["failed"][0]=True; pw["bank"][0]=0.0; pw["band"][0]="failed"; b.k.work(b.H,b.hive,b.dev,1,b.now)
print(b.dev["proc"]["dark"], b.k.gathers(b.hive,b.dev,0), [h.held for h in hs], b.k.vals(b.H,b.hive,b.dev,0,hs[0].n,hs[0].sm)["gword"], b.k.spark(b.H,b.hive,b.dev,by=b.unit("wright"),now=b.now))
print("== broken: rings & lingering pending arc")
b=ctx().bed(mind=False); b.fill("calm"); b.free("charge"); b.eco["line"]["charge"]=1.0; b.run(3); b.dev["st"]["on"]=False; ECO.draw_line(b.hive,"charge",.6); b.run(3); print("arc while stopped",len(b.fx("hollow_arc")))
b.dev["broken"]=True; b.run(2); print("ok broken")
print("== a pending bolt outlives its cause: hearts hot for 4gh")
b=ctx().bed(mind=False); hs=b.fill("calm"); b.free("charge"); b.eco["line"]["charge"]=1.0; b.run(3); b.dev["proc"]["arc_t"]=b.now
ECO.draw_line(b.hive,"charge",.6); b.run(3); print(b.dev["proc"].get("arc")); b.away(); b.run(3000,every=3000); print("after 60gh far:",b.dev["proc"].get("arc"),b.dev["proc"].get("arc_t"))
print("== far: a launch in a 1-gh beat")
b=ctx().bed(mind=False); b.fill("calm",out=True); b.free("charge"); b.eco["line"]["charge"]=1.0; b.far(1); b.dev["proc"]["c0"]=1.0
b.H.s.clock.t+=50; print(b.k.work(b.H,b.hive,b.dev,50,b.now), b.dev["proc"].get("arc"))

import sys, os, math, json, traceback
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
import tests.kinds as K
from sentient.hollow import stamp as ST, devices as D, cantor as C, economy as ECO, panel as P
from sentient.hollow import kindspec as KS
ctx=K.Ctx("inmost",5); GH=50.0
print("== her place at every rotation")
bed=ctx.bed(mind=False)
sp=ctx.specs()[0] if isinstance(ctx.specs(),(list,tuple)) else list(ctx.specs().values())[0]
if isinstance(sp,(list,tuple)): sp=sp[-1]
print({k:sp[k] for k in ("a","f","hub","stand","fp") if k in sp})
W=60;Dd=60
for rot in range(4):
    def tw(x,y,z,rot=rot):
        rx,rz=ST.rotate_xz(x,z,W,Dd,rot); return 1000+rx,40+y,2000+rz
    dev=bed.H.devices.make(bed.hive,dict(sp,kind="inmost"),tw,rot)
    fp=dev["fp"]; cx,cz=(fp[0]+fp[3]+1)/2,(fp[2]+fp[5]+1)/2
    b=dev["body"][0]; a=dev["a"]; v=(b[0]-cx,b[2]-cz); u=(a[0]+.5-cx,a[2]+.5-cz)
    print("  rot",rot,"axis",(cx,cz),"off %.2f %.2f"%v,"anchor dir %.1f %.1f"%u,"yaw %.2f"%b[3],"fwd",(round(math.sin(b[3]),2),round(math.cos(b[3]),2)),"g.win",dev["g"].get("win"),"ax",dev["g"].get("ax"))
print("== floor: rough seeds, two days at 40x and 200x, 5 profiles")
bad=0
for s in (1,2,3):
  for who in ("worst","drained","spent","strained","thin","old","angry","fresh"):
    for sc in (40.0,200.0):
        b=K.Ctx("inmost",s).bed(); 
        why=b.try_put(who)
        if why and not isinstance(why,str): pass
        ids=[x for x in b.dev["occ"] if x]
        if not ids: continue
        b.run(600 if sc==40 else 2400, scale=sc)
        n=b.H.s.npcs.active.get(ids[0])
        bl=n.body.blood_loss if n else None
        if n is None or not n.alive or bl>0.40 or n.body.hunger>0.9 or n.body.thirst>0.9: bad+=1; print("  ",s,who,sc,n and n.alive,bl)
print("  bad",bad, "guarded", dict(D.GUARDED) if hasattr(D,"GUARDED") else "")
print("== hidden player (creative) cuts and bleeds")
import sentient.hollow as HO, sentient.hollow.alarm as AL, sentient.hollow.panel as PN
b=K.Ctx("inmost",5).bed(mind=False); h=b.put("rested"); b.run(100)
o=AL.player_hidden; AL.player_hidden=lambda s:True
try:
    r1=b.act("cock"); b.run(10); r2=b.act("closecock"); r=b.act("cut",0)
    print("  ",r1,r2,r,"alarm",b.hive["alarm"],"sab",b.dev.get("sab"),"stumble",b.eco.get("stumble_t"))
finally: AL.player_hidden=o
print("== junk verbs"); b=K.Ctx("inmost",6).bed(); h=b.put("rested"); b.run(5); st=b.state()
for v,s,a in (("speak",0,"x"*999),("speak",0,None),("speak",0,{"a":1}),("speak",7,"name"),("cut",-1,None),("cut",True,None),("dial",None,["warm",float("nan")]),("dial",None,["warm",1e9]),("dial",None,["warm",30]),("dial",None,["nope",37]),("restart",None,None),("retune",None,None),("keep",None,None),("closecock",None,None),(None,None,None),(5,0,0)):
    try:
        p=b.panel(0); r=p.raw(v,s,a) if a is None or True else None
        print("  ",repr(v)[:12],repr(s),repr(a)[:20],"->",str(r)[:70],"held",h.held,"warm",P.dial(b.dev,"warm"))
    except Exception as e: print("  EXC",v,s,repr(a)[:20],repr(e)[:120])

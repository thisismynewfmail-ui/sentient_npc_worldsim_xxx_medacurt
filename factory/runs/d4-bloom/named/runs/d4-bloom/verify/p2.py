import os, sys
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import dev_bloom as B, economy as ECO
c=K.Ctx("bloom",9)
def donor(bed,h=48,never=True,**o):
    her=bed.put("rested",mob={"t":bed.now-h*50,"n":0,"last":None,"bar":False},**o)
    if never: bed.dev["proc"]["s"][0]["rib"]=1e9
    return her
S=lambda b:b.dev["proc"]["s"][0]
print("-- A end to end: chilled through the panel t s before the end")
for lead in (2,4,8,20):
    bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]["fl"]=[.3,0,0,0,0]
    b0=her.body.blood; bed.run(200-lead); r=bed.act("chill"); bed.run(lead+40); 
    print(lead,r.code,"held",her.held,"ml",S(bed)["ml"],"short of full, ml",round(her.body.blood_max-her.body.blood),"mode",S(bed)["mode"])
print("-- B rib due in the last seconds, end to end, by time scale")
for scale in (1.0,10.0,60.0):
    bed=c.bed(mind=False); her=donor(bed); 
    bed.run(150,scale=scale); s=S(bed); s["rib"]=3.995; bed.run(70,scale=scale)
    print(scale,"bar",her.med["mob"],"ml",S(bed)["ml"],"short ml",round(her.body.blood_max-her.body.blood),"h",S(bed)["h"])
print("-- C control: same without either"); bed=c.bed(mind=False); her=donor(bed); bed.run(220); print(round(her.body.blood_max-her.body.blood))
print("-- D out of the world, rib just before the end / chill")
for k in ("rib","chill","none"):
    bed=c.bed(mind=False); her=donor(bed); bed.run(50); bed.leave(her); bed.far(140,14)
    if k=="rib": S(bed)["rib"]=3.99
    if k=="chill": bed.dev["st"]["on"]=False
    bed.run(8,every=4) ; bed.run(30,every=5); print(k,S(bed)["mode"],"ml",S(bed)["ml"],"bl",her.med.get("bl"),her.med["mob"])
print("-- E blood short donor: loss .15 at entry"); bed=c.bed(mind=False); her=donor(bed,blood_loss=0.15); t=0
for i in range(20): bed.run(10); t=max(t,her.body.blood_loss)
print("max loss",t)
print("-- F fever stop / loss stop in tick: draws on?")
bed=c.bed(mind=False); her=donor(bed); bed.run(20); h=S(bed)["h"]; her.body.temp=38.2; bed.run(5); print("temp",her.body.temp,"h",h,"->",S(bed)["h"],"drawing",S(bed)["drawing"],"ml",S(bed)["ml"])
bed=c.bed(mind=False); her=donor(bed); bed.run(20); h=S(bed)["h"]; her.set(blood_loss=0.22); bed.run(5); print("loss",her.body.blood_loss,"h",h,"->",S(bed)["h"],"drawing",S(bed)["drawing"],"ml",S(bed)["ml"])
print("-- G barred woman's rib: memory/log out of world"); 
print("-- H override mid-collect"); bed=c.bed(mind=False); her=donor(bed); bed.run(40); print(bed.offers(0).keys()); 
r=bed.act("override",0); print(r.code,her.held,her.body.blood_loss,her.med["mob"])
print("-- I junk"); bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]["fl"]=[1.0,.5,0,0,0]; bed.run(5)
for v,a in (("flask",True),("flask",1),("flask",-1),("flask",1e9),("flask","0"),("flask",[0]),("wither",3),("chill",{}),("restart",None),("retune",None),("tonic",None),("cut",None),("grow",None),("dial",["clamp",2.0]),("dial",["clamp",0.0]),("dial",["clamp",float("nan")]),("dial",["xx",1])):
    a0=list(bed.dev["proc"]["fl"]); r=bed.D.panel_act("p",bed.dev["id"],v,a) if hasattr(bed.D,"panel_act") else bed.act(v,0,a); print(v,a,getattr(r,"code",r),a0==bed.dev["proc"]["fl"])
print("-- J corrupt saves")
for bad in ({"fl":"x","s":[{}]},{"s":[{"who":None}]},{"fl":[None]*5},{"s":[{"who":"w0","mode":"collect"}],"fl":[0]*5},[]):
    bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]=bad
    try: bed.run(5); bed.k.vals(bed.H,bed.hive,bed.dev,0,her.n,her.sm); print("ok",bad if len(str(bad))<60 else "...")
    except Exception as e: print("EXC",repr(e))

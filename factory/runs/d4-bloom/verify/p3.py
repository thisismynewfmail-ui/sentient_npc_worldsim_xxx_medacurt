import os, sys
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import kinds as K
from sentient.hollow import dev_bloom as B
c=K.Ctx("bloom",9)
def donor(bed,h=48,never=True,**o):
    her=bed.put("rested",mob={"t":bed.now-h*50,"n":0,"last":None,"bar":False},**o)
    if never: bed.dev["proc"]["s"][0]["rib"]=1e9
    return her
S=lambda b:b.dev["proc"]["s"][0]
real=B.Bloom.session_done
def sd(self,H,hive,dev,slot,nid,n,sm,now):
    s=dev["proc"]["s"][0]; b=n.body if n else None; a=(b.blood if b else None, s["ml"], s["h"], s["mode"])
    r=real(self,H,hive,dev,slot,nid,n,sm,now); z=(b.blood if b else None, s["ml"], s["h"], s["mode"])
    print("   session_done",[round(x,2) if isinstance(x,float) else x for x in a],"->",[round(x,2) if isinstance(x,float) else x for x in z],"vanished ml", round(a[0]+a[1]-z[0]-z[1],1) if b else None)
    return r
B.Bloom.session_done=sd
for lead in (2,5,10):
    print("chill",lead); bed=c.bed(mind=False); her=donor(bed); bed.dev["proc"]["fl"]=[.3,0,0,0,0]; bed.run(200-lead); print(bed.act("chill").code); bed.run(40)
for scale in (1.,10.,60.):
    print("rib scale",scale); bed=c.bed(mind=False); her=donor(bed); bed.run(100,scale=scale); S(bed)["rib"]=3.985; bed.run(140,scale=scale)
for scale in (1.,10.,60.):
    print("ichorless/plain scale",scale); bed=c.bed(mind=False); her=donor(bed); bed.run(240,scale=scale); print("h",S(bed))
print("-- persistent stops")
for what,v in (("temp",38.5),("blood_loss",0.22)):
    bed=c.bed(mind=False); her=donor(bed); bed.run(10); pl=her.med.get("plasma"); 
    for i in range(30):
        her.set(**{what:v}); bed.run(1)
    print(what,v,"ease",her.ah.get("ease") if her.held else None,"h",S(bed)["h"],"ml",S(bed)["ml"],"plasma",pl,her.med.get("plasma"),"held",her.held)

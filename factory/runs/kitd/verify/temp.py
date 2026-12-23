import sys, os
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,'tests')]; sys.dont_write_bytecode=True
import hollowstand as HS
from sentient.hollow import devices as D, kindspec as K
from sentient.life import body as BD
for t0,ex,w in ((37.2,0.1,1.37),(37.7,0.1,1.37),(37.7,0.5,1.4)):
    for s in (10.,120.,476.,1000.):
        b=BD.Body(sex="f",age=30.); b.temp=t0
        v=D.lethal_step(b,s,ex)
        ev=b.tick(s,dict(D.HIVE_ENV,warmth=w,exertion=ex),s/50.)
        print("start %.1f ex %.1f w %.2f step %6.0f: lethal_step=%s -> %.2f C alive=%s %s"%(t0,ex,w,s,v,b.temp,b.alive,b.cause_of_death))
b=BD.Body(sex="f",age=30.); b.temp=42.9; print("lethal_step at 42.9 C, 10 s:", D.lethal_step(b,10.,1.0)); b.temp=28.1; print("at 28.1:", D.lethal_step(b,10.,0.))
print("hard marks heat>=%.1f cold<=%.1f"%(37+D.FLOOR["heat"][2],37-D.FLOOR["cold"][2]))
def w(band,step=10.):
    hi=[];lo=[]
    for i in range(21):
        for wm in (0,.5,.9,1.4,2,3):
            for ad in (0,1.):
                for t,o in ((band[1],hi),(band[0],lo)):
                    b=BD.Body(sex="f",age=30.); b.temp=t; b.adrenaline=ad; b.energy=0.
                    b.tick(step,dict(D.HIVE_ENV,warmth=wm,exertion=i/20.),step/50.); o.append(b.temp)
    return max(hi),min(lo)
for band in ((35.9,37.7),(35.9,38.5),(34.0,39.5)): print("band",band,"one BODY_STEP worst hot %.2f cold %.2f"%w(band))
for k,v in K.SPECS.items():
    if v["body"] and tuple(v["body"]["temp_band"])!=(35.9,37.7): print(k,v["body"]["temp_band"],v["body"]["exertion"],v["body"]["warmth"])

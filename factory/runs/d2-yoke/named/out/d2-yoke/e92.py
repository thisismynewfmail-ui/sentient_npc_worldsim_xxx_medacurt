import sys,os
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
b=K.Ctx("yoke",seed=3).bed(mind=False); w=b.fill("rested")
for x in w: x.pin(energy=.95,tone=1.0,strain=0.0)
for i in range(11):
    b.run(5.0); p=b.dev["proc"]; print(round(b.now,1),"e",p.get("e"),"bond",p.get("bond"),b.dev["st"],{k:v for k,v in p.items() if k in("fit","w0","w1")})
b.run(100); print("after 3 gh e",b.dev["proc"].get("e"),[ (s.get("r"),s.get("d"),s.get("c"),s.get("w")) for s in (b.k.look(b.dev,0),b.k.look(b.dev,1))])

import sys,math,json,random
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.hollow import dev_drover as DR, devices as DV, economy as ECO
GH=50.0
def boom(b): return b.dev["st"]["w"]*4
def sect(s): print("\n==",s)
ctx=K.Ctx("drover",int(sys.argv[2]) if len(sys.argv)>2 else 7)
sect("A session of one ends during a halt; the others")
for wait in (0.0,1.0,2.0,2.9):
    b=ctx.bed(mind=False); q=[b.put("rested",energy=.9,tone=.4) for _ in range(3)]; b.run(10)
    b.k.place(b.dev,q[1].slot)["trip"]=.99999
    for _ in range(400):
        b.run(.1)
        if b.dev["proc"].get("slipper")==q[1].slot: break
    b.run(wait); w=boom(b); b.let_out(q[0],"end" if False else "freed"); t0=q[2].med["tone"]; b.run(GH)
    print("wait",wait,"slip",b.dev["st"]["slip"],"w at leaving %.3f"%w,"vmax",b.dev["proc"].get("vmax"),"boom after 1gh %.3f"%boom(b),"tone gained %.4f (want ~.08)"%(q[2].med["tone"]-t0))
sect("B far: rings of women, let out one after another in far beats, new ones put out of the world")
b=ctx.bed(mind=False); b.away()
for r in range(5):
    q=[b.put("rested",out=True,energy=.8,tone=.4) for _ in range(6)]
    ends=[x.sm["taken"].get("end_t") for x in q]
    b.far(GH*2,steps=4); 
    g=[round(x.sm["med"]["tone"]-.4,3) for x in q]
    v=b.dev["proc"].get("vmax")
    b.far(GH*2.2,steps=3)
    held=[x for x in b.dev["occ"] if x]
    print("round",r,"vmax",v,"gain in 2gh",g[:3],"still held",len(held),"vmax now",b.dev["proc"].get("vmax"),"w",b.dev["st"]["w"])
    for x in q:
        if x.held:
            b.let_out(x,"freed")
    print("   after leaving vmax",b.dev["proc"].get("vmax"))

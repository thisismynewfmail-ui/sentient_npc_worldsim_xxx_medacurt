import sys,os,copy,random,json,time
ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import test_hollow_transit as T
from sentient.hollow import ways as W, economy as ECO, hive_gen2 as G, logistics as L
from sentient.hollow.stamp import transform
for size in ("small","medium","large"):
    b=G.build(7,"harvest",size); plan=b if isinstance(b,dict) else b[0]
    plan=plan.get("meta",plan)
    print(size,"decks",plan["decks"][:3],"room sample",list(plan["rooms"].items())[0])
    ring=lambda d,f:{"id":"d%d.ring"%d,"m":"rack","deck":d,"loop":True,"k":.9,"pitch":2.0,"pts":[[1.45,f+5.5,1.45,28.55],[58.55,f+5.5,1.45,28.55],[58.55,f+5.5,58.55,28.55],[1.45,f+5.5,58.55,28.55]],"mix":[["haem",5],["gel",2]],"st":[{"id":"a","s":3.,"dev":None,"do":"drop","res":[],"p":[30,f,58],"stand":[30,f,57],"arm":"claw"}]}
    ways=[ring(2,-25),ring(3,-36)]
    H,h=T.rig(player=T.FAR)
    H.plans={h["id"]:dict(plan,ways=ways)}
    for rot in (0,1,2,3):
        h["rot"]=rot
        W.forget(); net=W.bind(H,h); tw,_=transform(h,H.plans[h["id"]])
        bad=0
        for _ in range(200):
            c=[random.randrange(0,60) for _ in range(3)]
            w=net.world([c[0]+.5,c[1],c[2]+.5]); t=tw(*c)
            if max(abs(w[0]-t[0]-.5),abs(w[1]-t[1]),abs(w[2]-t[2]-.5))>1e-6: bad+=1
            q=net.back(w)
            if max(abs(q[0]-c[0]-.5),abs(q[2]-c[2]-.5))>1e-6: bad+=1
        print(size,"rot",rot,"bad",bad)
    W.advance(H,h); w=net.ways["d2.ring"]
    print("halls",W.hall_of(h,"d2.ring"),W.hall_of(h,"d3.ring"),"len",w.len,"deck_at",net.deck_at(-19.5),net.deck_at(-30.5))
    class N: pass
    n=N(); n.pos=net.world([30,-25,58]); print(W.tell(H,h,n))

import sys,os; ROOT=os.getcwd(); sys.path[:0]=[ROOT,ROOT+"/tests"]; sys.dont_write_bytecode=True
import collections, test_hollow_transit as T
from sentient.hollow import ways as W, hive_gen2 as G
p=G.build_hive2(7,"harvest","medium"); f=-25
for k in ("choir_crown","throat_d2","crown_link","sanguine_link","warm_link","recovery_link"):print(k,p["rooms"][k]["box"],p["rooms"][k].get("segs"),p["rooms"][k]["kind"])
way={"id":"d2.ring","m":"rack","deck":2,"loop":True,"k":.9,"pitch":2.0,"pts":[[1.45,f+5.5,1.45,28.55],[58.55,f+5.5,1.45,28.55],[58.55,f+5.5,58.55,28.55],[1.45,f+5.5,58.55,28.55]],"mix":[["haem",5]],"st":[]}
H,h=T.rig(player=T.FAR); H.plans={h["id"]:dict(p,ways=[way])}; W.forget(); net=W.bind(H,h); W.advance(H,h); w=net.ways["d2.ring"]
m=W._hall_marks(net,w); print(collections.Counter(x[1] for x in m))
print([(s,[round(c,1) for c in w.at(s)[:3]]) for s,k in m if k=="choir_crown"][:12])
# belt / hoist told as racks overhead
H,h=T.rig(player=T.LOOMS); W.advance(H,h); net=W._net(h)
class N: id="z"; d={}
for wid in ("loop2","lift"):
    w=net.ways[wid]; n=N(); n.pos=net.world(w.at(3.0)[:3]); print(wid,w.m,W.near(H,n.pos,hive=h)[0]["way"],W.tell(H,h,n))
    cm={}; W.notice(H,n,h,cm,H.now(),"count"); W.halt(H,h,wid,"u"); H.s.clock.t+=5; W.advance(H,h); print(W.notice(H,n,h,cm,H.now(),"count"))

import sys, os
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-tally-server"
sys.path[:0]=[W, W+"/tests"]
import test_hollow_growth as G
from sentient.hollow import devices as D
from sentient.hollow import dev_tally as T
from sentient.sim.entities import ItemEntity
from sentient.core import errors
def scene(X):
    H,h,s=X.H,X.h,X.s
    ds=[d for d in h["devices"].values() if d["kind"]=="tally"] if isinstance(h["devices"],dict) else [d for d in h["devices"] if d["kind"]=="tally"]
    G.check(len(ds)==1,"one Tally Spindle in the hive (%s)"%[(d["id"],d.get("deck"),d.get("hall"),d["a"]) for d in ds]); dev=ds[0]
    K=D.KINDS["tally"]; now=s.clock.t
    held=T.held_nids(h) if len(T.held_nids.__code__.co_varnames[:T.held_nids.__code__.co_argcount])==1 else T.held_nids(H,h)
    held=list(held); print("held",held[:6])
    idx=s.npcs.index
    n=0
    pool=held or [k for k,v in idx.items() if v.get("alive") and int(v.get("age",30) or 30)>=21 and not v.get("hcaste")][:3]
    for i,nid in enumerate(pool[:3]):
        idx[nid].setdefault("med",{})["band"]="w%d"%i; n+=1
    def run(k,d=5.0):
        for _ in range(k):
            s.clock.t+=d; H.devices.work(h,d,s.clock.t); G.ticks(s,1)
    run(3)
    print("bands",n,"census",T.census(h),"st",dev["st"])
    run(3); print("census",{k:(r.get("name"),r.get("col"),r.get("dev"),r.get("hall"),r.get("q")) for k,r in T.census(h).items()},dev["st"],dev.get("on"))
    a=dev["a"]; T.census(h)["zz"]={"nid":pool[0] if pool else "x","name":"Lost One","col":"green","why":"well","t":s.clock.t,"q":5.0,"dim":False,"deck":1,"pos":[a[0]+.5,a[1],a[2]-2.5]}
    G.load_round(s,a[0],a[2],1); e=s.entities.drop({"k":"hive_band","n":1},[a[0]+.5,a[1]+.2,a[2]-2.5],vel=(0,0,0))
    print("ent",e.id,e.pos,[x.id for x in s.entities.near(tuple(e.pos),3)]); run(2); print("stray",T.census(h).get("zz"),T._hall_at(H,h,[a[0]+.5,a[1],a[2]-2.5]))
    G.check(T.census(h).get("zz",{}).get("stray"),"a band lying in the hive answers")
    run(80); r=T.census(h).get("zz"); print("later",r,"alarm",h.get("alarm"),[k["k"] if isinstance(k,dict) and "k" in k else k for k in (dev.get("plog") or [])][-4:],"tray",dev["tray"], "keepers",len(H.units_of(h,"keeper")))
    G.check(r and r.get("fooled") and r.get("dim") and not s.entities.near((a[0]+.5,a[1],a[2]-2.5),3),"unseen, the Keepers find it: missing, the band gone from the floor")
    lost=[k for k in T.census(h) if k!="zz"][:1]; idx[T.census(h)[lost[0]]["nid"]]["med"].pop("band") if lost else None
    run(3); print("unheard",T.census(h).get(lost[0]) if lost else None); run(260); print("a day on",T.census(h).get(lost[0]) if lost else None, dev["st"])
    G.check(lost and T.census(h)[lost[0]]["dim"],"a band off out of the world: dark after a game day")
    G.check(not errors.counts(),"no error %s"%(errors.counts(),))
if __name__=="__main__":
    import multiprocessing; multiprocessing.freeze_support()
    G.WORLD=[("tally",scene)]; G.world(int(sys.argv[1])); print("bad:",getattr(G,"FAILED",None) or getattr(G,"FAILS",None))

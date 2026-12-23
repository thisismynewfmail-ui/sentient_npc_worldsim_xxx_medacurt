import sys,os,time,tempfile,shutil,random,math,collections
sys.path[:0]=[os.getcwd(),"tests"]
import test_hollow_factory_world as T
from sentient.world import blocks as BL
def main():
    data=tempfile.mkdtemp(prefix="who_"); run=T.Run(data).new(4242); s=run.s; H=run.H
    run.ticks(5); h=H.found_hive(None,random.Random(1),"labor","small",at=(1349,1519),why="admin"); print(h and h["id"])
    w=s.world
    for c in h["a"]["vaults"][:3]:
        run.around(c[0],c[2],1); print("vault cell",c,[(dy,BL.BLOCKS[w.get(c[0],c[1]+dy,c[2]) or 0]["name"]) for dy in range(-8,3)])
    kinds={}
    for d in h["devices"].values(): kinds.setdefault(d["kind"],d)
    for k,d in kinds.items():
        c=d.get("stand") or d["a"]; run.around(d["a"][0],d["a"][2],1); s.player.pos=[c[0]+.5,c[1]+.05,c[2]+.5]; run.ws.sent.clear(); n0=dict(run.ws.n)
        s._handle(run.conn,{"t":"use_block","x":d["a"][0],"y":d["a"][1],"z":d["a"][2],"face":1}); run.ticks(2)
        print(k,"stand",d.get("stand"),"a",d["a"],"block",BL.BLOCKS[w.get(*d["a"]) or 0]["name"],{x:n-n0.get(x,0) for x,n in run.ws.n.items() if x.startswith("hdev_open") and n>n0.get(x,0)})
    T0=T.tour(h); s.player.pos=list(T0[len(T0)//2]); run.around(h["x"],h["z"],5)
    run.ticks(600)
    for n in list(s.npcs.active.values()):
        if n.id in h["units"] or n.id in h["captives"]: continue
        if H.inside(h,n.pos,4): print("STRANGER",n.id,n.d.get("name"),n.sex,n.age,n.d.get("species"),n.pos)
    for u in h["units"]:
        n=s.npcs.active.get(u); 
        if n: print("unit",u,n.d.get("name"),n.sex,(n.d.get("hollow") or {}).get("caste"),(n.d.get("hollow") or {}).get("form"),[round(x) for x in n.pos],"act",getattr(getattr(n,"action",None),"__class__",type(None)).__name__,"anim",n.anim)
    for u in h["captives"]:
        n=s.npcs.active.get(u)
        if n: print("cap",u,n.d.get("name"),(n.d.get("taken") or {}).get("stage"),[round(x) for x in n.pos],getattr(getattr(n,"action",None),"__class__",type(None)).__name__)
    run.unload(); shutil.rmtree(data,ignore_errors=True)
if __name__=="__main__":
    import multiprocessing; multiprocessing.freeze_support(); main()

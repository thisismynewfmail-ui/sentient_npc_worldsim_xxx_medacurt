"""server probes of the Choir Lung"""
import sys, os, math, json, copy, random
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-lung-server"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from sentient.hollow import economy as ECO, dev_lung as DL, panel as P
Q=dict(fear=0.0,anger=0.0,nausea=0.0)
seed=int(os.environ.get("FUZZ_SEED","5"))
random.seed(seed)
r=TK.Run("lung",seed,verbose=False)
ctx=r.ctx()
def ring(n=6,**kw):
    bed=ctx.bed(mind=False,**kw); six=[bed.put("rested",**Q) for _ in range(n)]
    for h in six: h.med.setdefault("grade",{})["nerve"]=0.5
    bed.run(5); return bed,six
def still(six,**o):
    for h in six:
        if h.held: h.set(**dict(Q,**o))
def vals(bed,slot=0): return bed.panel(slot,"hive").vals
def sec(name):
    print("\n==",name,flush=True)
def go(name,f):
    sec(name)
    try: f()
    except Exception:
        import traceback; traceback.print_exc()
def vines():
    bed,six=ring()
    for _ in range(3): still(six); bed.run(30)
    print("masks on: eco.pacers",bed.eco["pacers"],"worn",bin(bed.dev["st"]["mask"]))
    print("decouple",bed.act("decouple").ok)
    for _ in range(3): still(six); bed.run(30)
    k=bed.k; v=k.vals(bed.H,bed.hive,bed.dev,0,six[0].n,six[0].sm)
    print("decoupled: eco.pacers (what the vines get)",bed.eco["pacers"],"panel vines",v["vines"],"worn",v["worn"], "beds edge",v["way"]["e"]["beds"])
    for x in ("valve1","valve2","valve3"): print(x,bed.act(x).ok)
    for _ in range(3): still(six); bed.run(30)
    v=k.vals(bed.H,bed.hive,bed.dev,0,six[0].n,six[0].sm)
    print("stilled: eco.pacers",bed.eco["pacers"],"panel vines",v["vines"])
go("vines",vines)
def tags():
    bed,six=ring()
    for _ in range(4): still(six); bed.run(50)
    print("before", {k:round(v,3) for k,v in bed.eco["line"].items() if k in("rhythm","pneuma")})
    r=bed.act("decouple"); print("decouple",r.ok,r.code,r.text)
    print("tags after decouple:",bed.eco.get("tags") or bed.eco.get("tag"))
    for _ in range(8): still(six); bed.run(50)
    print("8 gh.. after", {k:round(v,3) for k,v in bed.eco["line"].items() if k in("rhythm","pneuma")},"tags",bed.eco.get("tags") or bed.eco.get("tag"))
go("tags on a partial still",tags)
def stop_after():
    bed,six=ring()
    for v in ("decouple","valve1","valve2","valve3"): bed.act(v)
    print("holds",bed.eco["hold"])
    print("restart",bed.do("restart")); print("holds after a Wright",bed.eco["hold"])
    for _ in range(3): still(six); bed.run(30)
    v=bed.k.vals(bed.H,bed.hive,bed.dev,0,six[0].n,six[0].sm)
    print("after restart: rhythm",bed.eco["line"]["rhythm"],"pneuma",bed.eco["line"]["pneuma"],"word",v["word"],"gives",v["gives"],"rhythm0",v["rhythm0"],"mask",v["worn"])
    t=0
    while bed.eco["line"]["rhythm"]<=0.301 and t<400:
        still(six); bed.run(5); t+=5
    print("rhythm rises after",t+90,"s; hold was 100 s")
go("after a restart",stop_after)

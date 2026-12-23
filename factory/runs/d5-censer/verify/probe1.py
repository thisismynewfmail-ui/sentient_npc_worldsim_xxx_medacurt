import sys, os, json, math, random, copy
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
from sentient.hollow import dev_censer as DC, economy as ECO, devices as D
import inspect
ctx = K.Ctx("censer") if len(inspect.signature(K.Ctx.__init__).parameters)<3 else K.Ctx("censer", 5)
k=ctx.k
def P(*a): print(*a, flush=True)
# 1 fear returns?
bed=ctx.bed(); w=[T.under(bed,r=1+i,turn=i,**T.WILD) for i in range(4)]
T.life(bed,60); f=[]
for i in range(20):
    T.life(bed,30); f.append((round(w[0].feel("fear"),3), bed.dev["st"]["hz"], round(w[0].body.sedation,3), round(w[0].n.mind.stress,3)))
P("1 fear, never held:", f)
# control: no censer working (capped)
bed=ctx.bed(); w=[T.under(bed,r=1+i,turn=i,**T.WILD) for i in range(4)]
bed.dev["st"]["cap"]=True; T.life(bed,600); P("1c capped control fear", w[0].feel("fear"))
# purge gives it back?
bed=ctx.bed(); w=[T.under(bed,r=1+i,turn=i,**T.WILD) for i in range(4)]
T.life(bed,110); a=w[0].feel("fear"); r=bed.act("purge"); T.life(bed,30); P("1p purge:",r.ok,"fear before",a,"after",w[0].feel("fear"),"hz",bed.dev["st"]["hz"])
# 2 purge brings the next breath sooner?
def starts(purge):
    bed=ctx.bed(); T.loud(bed); n=0; done=False
    for i in range(600):
        bed.far(1)
        if purge and not done and k.look(bed.dev)["n"]==1: bed.far(5); bed.act("purge"); done=True
    return [round(t-bed.t0,1) for t in k.look(bed.dev)["times"]]
P("2 starts plain",starts(False),"purged",starts(True))
for v in (0.65,0.8,1.0):
    out=[]
    for pu in (0,1):
        bed=ctx.bed(); T.loud(bed,v); done=0
        for i in range(600):
            bed.far(1)
            if pu and k.look(bed.dev)["b0"] is not None: bed.act("purge")
        out.append([round(t-bed.t0,1) for t in k.look(bed.dev)["times"]])
    P("2 v",v,out)
# 3 big dtc
bed=ctx.bed(); T.loud(bed); her=T.under(bed,**T.QUIET); bed.far(50,50); s0=her.n.mind.stress; her.n.mind.stress=0.9
bed.far(1200,1); P("3 one-day step with her under it: effects",her.body.effects,"stress",her.n.mind.stress)
bed=ctx.bed(); T.loud(bed); her=T.under(bed,**T.QUIET); her.n.mind.stress=0.9; bed.far(1200,1200); P("3 1200 steps stress",her.n.mind.stress, her.body.effects)
bed=ctx.bed(); T.loud(bed); her=T.under(bed,**T.QUIET); bed.far(60,60); bed.far(100,1); her.n.pos[0]+=60; e=copy.deepcopy(her.body.effects); P("3 far step 100s then walks out: effect lasts", e)
# 4 save round trip mid-breath
bed=ctx.bed(); T.loud(bed); her=T.under(bed,**T.WILD); T.life(bed,80)
bed.hive["devices"][bed.dev["id"]]
j=json.loads(json.dumps(bed.dev)); P("4 json same", j==bed.dev, json.dumps(her.body.to_json()["effects"]))
from sentient.life.body import Body
b2=Body.from_json(json.loads(json.dumps(her.body.to_json()))); b2.tick(1,{}); P("4 body reload sed",b2.sedation)
# damaged records
for bad in ({}, {"doses":"x"}, {"doses":None,"times":None}, None, {"dq":float("nan")}):
    bed=ctx.bed(); T.loud(bed); bed.dev["proc"]=copy.deepcopy(bad) if bad is not None else None
    try: bed.far(100,10); bed.panel().vals; P("4 bad proc",bad,"ok", bed.dev["st"])
    except Exception as e: P("4 bad proc",bad,"RAISES",type(e).__name__,e)
# 5 junk dials
bed=ctx.bed()
for a in (["thr",0.1],["thr",0.59],["thr",-1],["thr",float("nan")],["thr",float("inf")],["thr","0.9"],["thr",None],["thr",[1]],["thr"],[],"thr",{"thr":0.9},["x",1],["thr",5],["thr",True],["thr",0.7],["thr",0.65],["thr",0.6]):
    try: r=bed.act("dial",arg=a); P("5",a,r.ok,r.why if hasattr(r,'why') else r, "thr",k.thr(bed.dev))
    except Exception as e: P("5",a,"RAISES",type(e).__name__,e)
# 6 canister repeated, tray state, inventory full
bed=ctx.bed(); k.look(bed.dev); k.proc(bed.dev)["doses"]=24
inv=bed.H.s.player.inv
P("6 slots",len(inv.slots))
sv=list(inv.slots)
for i in range(len(inv.slots)): inv.slots[i]={"k":"stone","n":9999}
r=bed.act("canister"); P("6 full inventory:",r, k.look(bed.dev)["doses"], bed.dev.get("tray"), len(bed.sent))
# 7 stopped/broken verbs
bed=ctx.bed(); T.loud(bed); bed.far(80,80); bed.dev["broken"]=True; bed.dev["st"]["on"]=False
P("7 broken offers",list(bed.offers()), "hz",bed.dev["st"]["hz"]); bed.far(300,30); P("7 broken after 300",bed.dev["st"], k.eco_units(bed.hive,bed.dev,"calm",()))

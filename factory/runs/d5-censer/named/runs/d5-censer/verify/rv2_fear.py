import sys, os, json, random
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
from sentient.hollow import dev_censer as DC
ctx=K.Ctx("censer",5)
def step(bed,her):
    her.n.mind.decay(1.0); bed.far(1)
def fright(her,a): e=her.n.mind.emotions; x=e.get("fear",0); e["fear"]=x+(1-x)*a
def calm(her,a): e=her.n.mind.emotions; e["fear"]=e.get("fear",0)*a
for seed in range(6):
    r=random.Random(seed); evs=[(r.randrange(20,560),r.choice([fright,calm]),r.uniform(.1,.7)) for _ in range(12)]
    end=[]
    for cap in (True,False):
        bed=ctx.bed(); T.loud(bed); her=T.under(bed,r=3,fear=.9,anxiety=0,anger=0); bed.dev["st"]["cap"]=cap
        for i in range(600):
            for t,f,a in evs:
                if t==i: f(her,a)
            if i==200: bed.dev["proc"]=json.loads(json.dumps(bed.dev["proc"]))
            if i==590: her.n.pos[0]+=60
            step(bed,her)
        for i in range(60): step(bed,her)
        end.append((round(her.feel("fear"),4),bed.k.look(bed.dev)["n"],len(bed.k.look(bed.dev)["eyes"])))
    print("seed",seed,"capped",end[0],"breathing",end[1])
# out of the world in the haze and back after gap s (nobody else touches her)
for gap in (20,59,120):
    bed=ctx.bed(); T.loud(bed); her=T.under(bed,r=3,fear=1.0,anxiety=0,anger=0); bed.far(110,110)
    a=bed.H.s.npcs.active; n=a.pop(her.nid); f0=n.mind.emotions["fear"]
    bed.act("purge"); bed.far(gap,gap); a[her.nid]=n; bed.far(60,60)
    print("away",gap,"s: in haze",round(f0,3),"afterwards",round(n.mind.emotions["fear"],3), "id type",type(her.nid))
# broken / cap / dark while she is in it
for how in ("break","cap","dark"):
    bed=ctx.bed(); T.loud(bed); her=T.under(bed,r=3,fear=1.0,anxiety=0,anger=0); bed.far(110,110); f0=her.feel("fear")
    if how=="break": bed.dev["broken"]=True; bed.dev["st"]["on"]=False
    if how=="cap": bed.act("brake"); bed.act("cap")
    if how=="dark": bed.band("shed",deck=1)
    bed.far(250,250); print(how,round(f0,3),round(her.feel("fear"),4),her.body.effects)

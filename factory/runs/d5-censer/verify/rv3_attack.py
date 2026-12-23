import sys, os, json, copy
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
ctx=K.Ctx("censer",5)
def mk(f=1.0):
    bed=ctx.bed(); T.loud(bed); her=T.under(bed,r=3,fear=f,anxiety=0,anger=0); bed.far(110,110); return bed,her,bed.H.s.npcs.active
S=lambda bed,n:(round(n.mind.emotions["fear"],3),bed.dev["st"]["hz"],bed.dev["proc"]["eyes"].get(n.id),T.breaths(bed))
# 1: the 120 s line of rv2_fear: why 0.7?
for gap in (59,120):
    bed,her,a=mk(); n=a.pop(her.nid); bed.act("purge"); bed.far(gap,gap); a[her.nid]=n
    print("loud ward, away",gap,"back:",S(bed,n)); bed.far(60,60); print("   60 s on",S(bed,n)); T.loud(bed,0.0); bed.far(400,100); print("   air clear",S(bed,n))
# 2: machine capped / broken / dark / off while she is away
for how in ("cap","break","dark","off"):
    bed,her,a=mk(.9); n=a.pop(her.nid)
    if how=="break": bed.dev["broken"]=True; bed.dev["st"]["on"]=False
    if how=="cap": bed.act("brake"); bed.act("cap")
    if how=="dark": bed.band("shed",deck=1)
    if how=="off": bed.dev["st"]["on"]=False
    bed.far(500,10); a[her.nid]=n; bed.far(5,5); print("away with",how,S(bed,n))
# 3: back at very short beats, fear changed in the record meanwhile; back in one long step
for nf in (0.35,0.63,0.9,0.0):
    bed,her,a=mk(.9); n=a.pop(her.nid); T.loud(bed,0.0); bed.far(500,10); n.mind.emotions["fear"]=nf; a[her.nid]=n; bed.far(.5,1); print("record fear",nf,"->",S(bed,n))
bed,her,a=mk(.9); n=a.pop(her.nid); T.loud(bed,0.0); bed.far(500,10); a[her.nid]=n; bed.far(1200,1); print("one step of a day",S(bed,n))
# 4: back at full haze: seen once, no compounding
bed,her,a=mk(.9)
for i in range(8):
    n=a.pop(her.nid); bed.far(7,7); a[her.nid]=n; bed.far(3,3)
print("flicker in and out of the world",S(bed,n)); T.loud(bed,0.0); bed.far(400,100); print("   clear",S(bed,n))
# 5: many beats while away do not grow; proc sound after JSON
bed,her,a=mk(.9); n=a.pop(her.nid); bed.far(3000,300); p=json.loads(json.dumps(bed.dev["proc"])); print("away long eyes",p["eyes"],"sound",bed.k.sound(p))
# 6: two lenses: a second censer's haze on her while the first still has her line
from sentient.hollow import dev_censer as DC
def two(first_a):
    bed,her,a=mk(.9); n=her.n; k=bed.k; H=bed.H; A=bed.dev["proc"]["eyes"]; B={}; t=bed.now
    for s in range(1,200):
        t+=1
        f=lambda:(k.haze_on(A,n,A[n.id][2]*__import__("math").exp(-1/15) if n.id in A else 0,1,t))
        g=lambda:k.haze_on(B,n,min(1,s/20) if s<100 else max(0,1-(s-100)/50),1,t)
        (f(),g()) if first_a else (g(),f())
    return round(n.mind.emotions["fear"],3),A,B
print("walked at once from one haze into another (own .9): A first",two(True),"B first",two(False))

import sys, os
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
ctx=K.Ctx("censer",5)
# several times: the player leaves in mid-breath (she is out of the world, her mind stands still) and is back later
bed=ctx.bed(); T.loud(bed); her=T.under(bed,r=3,fear=1.0,anxiety=0,anger=0); a=bed.H.s.npcs.active; out=[]
for k in range(4):
    n0=T.breaths(bed)
    while T.breaths(bed)==n0: bed.far(1)
    bed.far(60,60); n=a.pop(her.nid); bed.far(400,80)
    T.loud(bed,0.0); bed.far(400,80); a[her.nid]=n; bed.far(30,30)
    out.append((round(n.mind.emotions["fear"],3),bed.dev["st"]["hz"],len(bed.dev["proc"]["eyes"]))); T.loud(bed)
print("fear 1.0; after each absence, air clear (fear, hz, eyes):",out)

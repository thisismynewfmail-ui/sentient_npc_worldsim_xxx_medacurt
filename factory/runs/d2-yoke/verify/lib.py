import sys, copy, json, math, random
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1]+'/tests')
import kinds as KT
from kinds import *
C=KT.Ctx('yoke', int(sys.argv[2]) if len(sys.argv)>2 else 5)
OFF=dict(carry=0.,rest=0.,defy=0.)
def pair(who='rested',mind=False,pin=True,**kw):
    bed=C.bed(mind=mind,**kw); a,b=bed.fill(who)
    if pin:
        for x in(a,b): x.set(tone=1.0); x.pin(**OFF)
    bed.run(2.0); return bed,a,b

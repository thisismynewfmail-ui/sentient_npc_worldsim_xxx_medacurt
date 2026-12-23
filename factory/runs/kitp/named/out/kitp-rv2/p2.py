# asleep by the running mind, not by setting rt; several kinds, near & after time; night & tired
import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; kinds=sys.argv[1:]; sys.argv=sys.argv[:1]
import collections
import test_hollow_controls_fuzz as FZ
from sentient.hollow import panel as P, captive_mind as CM
for kd in kinds:
    try:
        W=FZ.Walker(kd,5,witness=False); n=W.H.s.npcs.active[W.dev["occ"][0]]
        got=collections.Counter()
        for i in range(400):
            n.body.energy=min(n.body.energy,.3); n.body.thirst=min(n.body.thirst,.1); n.body.hunger=min(n.body.hunger,.1)
            W.advance(2.0)
            if not W.dev["occ"][0]: break
            k,C=P.kind_of(W.dev,W.H,W.hive); c=P.Ctx(W.H,W.hive,W.dev,k,C,0,W.H.devices)
            rt=n.ahold_rt; got[(rt.get("cm"),rt.get("mode"),P._doing(c),P._her_tone(c))]+=1
        print(kd,i,[x for x in got.items() if x[0][1] in("doze","dream") or x[0][3]==4 or "sleep" in str(x[0][2])])
    except Exception as e: print(kd,"ERR",repr(e))

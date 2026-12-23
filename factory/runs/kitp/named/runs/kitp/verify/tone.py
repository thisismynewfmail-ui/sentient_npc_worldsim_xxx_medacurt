import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import test_hollow_controls_fuzz as FZ
from sentient.hollow import panel as P, devices as D, captive_mind as CM
def tone(W,mode=None,**kw):
    n=W.H.s.npcs.active[W.dev["occ"][0]]; b=n.body
    b.energy,b.thirst,b.hunger,b.blood,b.pain,b.temp,n.mind.stress=.9,0.,0.,b.blood_max,0.,37.,0.
    for k,v in kw.items(): setattr(b,k,v)
    if mode: W.H.devices._rt(n,W.H.now())["mode"]=mode
    k,C=P.kind_of(W.dev,W.H,W.hive); c=P.Ctx(W.H,W.hive,W.dev,k,C,0,W.H.devices)
    return P._her_tone(c),P._doing(c)
for kd in sys.argv[1:]:
    try:
        W=FZ.Walker(kd,5,witness=False)
        print(kd,"rested",tone(W))
        for m in ("doze","sleep","dream"):
            print("   mode",m,"rested",tone(W,m),"| energy .44",tone(W,m,energy=.44),"| thirst .35",tone(W,m,thirst=.35))
    except Exception as e: print(kd,"ERR",repr(e))

import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; sys.argv=sys.argv[:1]
import test_hollow_panel_kind as KG
from sentient.hollow import panel as P, devices as D
KG.KIND="bloom"
W=KG.world(fill=True,seed=11,pack=KG.PACK,warm=0.0); print("warm 0 occ",W.dev["occ"])
for w in (2.,60.,600.):
    W=KG.world(fill=True,seed=11,pack=KG.PACK,warm=w); print("warm",w,"occ",W.dev["occ"],"st",{k:v for k,v in W.dev["st"].items() if k in("on","mode","ph")}, "log",[e["text"] for e in list(W.H.devices.logs.get(W.dev["id"]) or ())])

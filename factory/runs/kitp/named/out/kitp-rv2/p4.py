# bloom: which verbs does the gate judge now? + a per-place pick whose choice exists at one place only
import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; sys.argv=sys.argv[:1]
import test_hollow_panel_ground as G
from test_hollow_panel_ground import *
P=G.P
G.kind("tk_pp",P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free"),P.Verb("ease","care",on="slot",label="Ease",arg=P.ArgSpec.pick(lambda c:[c.slot]),do=lambda *a:None)],
  tabs={"held":[P.Wd.button("ease",label="K%d"%i,w="k%d"%i,arg=i) for i in range(3)]}),slots=3)
G.KG.KIND="tk_pp"; W=G.KG.world(warm=0.0)
for f in range(3):
    v=P.values(W.H,W.hive,W.dev,f,"held",W.H.devices); print("focus",f,[v["k%d"%i]["en"] for i in range(3)])

import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
sys.argv=sys.argv[:1]
import test_hollow_panel_ground as G
from test_hollow_panel_ground import *
P=G.P; KG=G.KG
print([n for n in dir(KG) if n.startswith("sec_")])
G.kind("tk_dead",P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free"),P.Verb("hush","sabotage",label="Hush",effect="stop",when=lambda c: False),
   P.Verb("typo","care",on="slot",label="Ease",do=lambda *a:None,when=lambda c: c.v["st.nosuch"])],
   dials=[P.Dial("pace","Pace",lim=0.4,when=lambda c: False)]))
KG.KIND="tk_dead"
k=G.DV.KINDS["tk_dead"]; C=P.compiled("tk_dead")
n0=len(getattr(KG,"FAILS",[]) or [])
KG.sec_verbs(k,C); KG.sec_care(k,C)

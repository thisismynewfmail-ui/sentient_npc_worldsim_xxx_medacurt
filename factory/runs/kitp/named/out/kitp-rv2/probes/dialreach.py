# a dial that can never be turned, a second one that works; the kind's own file has the key the gate's message asks for
import sys,os,types,io,contextlib
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; sys.argv=sys.argv[:1]
import test_hollow_panel_ground as G
from test_hollow_panel_ground import *
from sentient.hollow import kindspec as KS
P=G.P; KG=G.KG
G.kind("tk_dd",P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free")],
   dials=[P.Dial("pace","Pace",lim=0.4),P.Dial("dead","Dead",lim=0.4,when=lambda c:"It is rusted.")]))
C=P.compiled("tk_dd"); KS.SPECS["tk_dd"].update(verbs=dict(C.classes),effects=dict(C.effects))
KG.KIND="tk_dd"
print("own_moments (no file):",KG.own_moments())
print("--- without REACH"); KG.sec_verbs(G.DV.KINDS["tk_dd"],C)
KG.own_moments=lambda:{"dial.dead"}
print("--- with REACH['verb:dial.dead']"); n=len(KG.FAILS); KG.sec_verbs(G.DV.KINDS["tk_dd"],C); print("new fails",KG.FAILS[n:])

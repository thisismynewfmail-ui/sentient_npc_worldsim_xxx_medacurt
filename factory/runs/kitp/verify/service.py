import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import devices as D,kindspec as KS,panel as P
import hollowstand as HS
# a row as the handbook's rule breaks it: free only; the table has a dial + sabotage
cls=type("K",(D.Kind,),dict(kind="tk_sv",slots=1,holds=True,label="Sv",describe="A test kind.",controls=P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free"),P.Verb("hush","sabotage",label="Hush it",effect="stop")],dials=[P.Dial("pace","Pace")])))
KS.SPECS["tk_sv"]=dict(KS.SPECS["stepmill"],key="tk_sv",verbs={"free":"release"},effects={})
P.compile_controls(cls); print("row verbs",KS.SPECS["tk_sv"]["verbs"],"jobs",[c["job"] for c in KS.chores_for("tk_sv",2)])

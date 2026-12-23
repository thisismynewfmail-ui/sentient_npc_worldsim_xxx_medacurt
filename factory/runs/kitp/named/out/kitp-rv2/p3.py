import sys,os,time
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; sys.argv=sys.argv[:1]
import test_hollow_panel_ground as G
from test_hollow_panel_ground import *
P=G.P
def ms(fn):
    b=9
    for _ in range(40):
        t=time.thread_time()
        for _ in range(40): fn()
        b=min(b,(time.thread_time()-t)/40*1e3)
    return round(b,3)
for s in (1,4,8,10):
    key="tk_p"+"abcdefghij"[s-1]
    G.kind(key,P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free")],dials=[P.Dial("pace","Pace")],slotmap={"fields":[("x","Pull","","fn:x")]}),slots=s,vals=lambda self,*a:{"x":.5})
    G.KG.KIND=key; W=G.KG.world(warm=0.0)
    print(s,sum(map(bool,W.dev["occ"])),ms(lambda:P.values(W.H,W.hive,W.dev,0,"held",W.H.devices)))

import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
import test_hollow_panel_ground as G
from test_hollow_panel_ground import *
P=G.P
box=[list(range(16))]
G.kind("tk_k",P.Controls(verbs=[P.Verb("mute","sabotage",label="M",arg=P.ArgSpec.pick(lambda c: box[0]),tab="tamper",do=lambda *a:None)],
  tabs={"tamper":[P.Wd.button("mute",label="C%d"%(i+1),w="m%d"%i,arg=i) for i in range(16)]}))
W=G.World("tk_k"); box[0]=[0,1]
G.FZ.view(W,W.conn,W.dev,0,"tamper")
v=P.values(W.H,W.hive,W.dev,0,"tamper",W.H.devices)
print("m1",v["m1"],"m9",v["m9"]); print("press gone key:",W.act("mute",arg=9)); print("press live key:",W.act("mute",arg=1))

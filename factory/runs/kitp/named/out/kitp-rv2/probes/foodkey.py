import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]; sys.argv=sys.argv[:1]
import test_hollow_panel_ground as G
from test_hollow_panel_ground import *
P=G.P
from sentient.items import items as I
foods=[k for k in ("bread","apple","baked_potato","carrot") if (I.get(k) or {}).get("cat")=="food"]; print("foods",foods)
G.kind("tk_f",P.Controls(verbs=[P.Verb("free","release",on="slot",label="Free her",fx="free"),P.Verb("feed","care",on="slot",label="Feed her",needs="food",do=lambda *a:None)],
  tabs={"held":[P.Wd.button("free")]+[P.Wd.button("feed",label="Give %s"%f,w="f%d"%i,arg=f) for i,f in enumerate(foods[:2])]}))
W=G.World("tk_f",pack=[(foods[1],2)])
def show(tag):
    W.at(0) if hasattr(W,"at") else None
    G.FZ.view(W,W.conn,W.dev,0,"held")
    v=P.values(W.H,W.hive,W.dev,0,"held",W.H.devices); print(tag,{k:v[k] for k in ("f0","f1")})
show("carrying only "+foods[1])
for f in foods[:2]: print("press",f,{k:x for k,x in (W.act("feed",0,arg=f) or {}).items() if k in("ok","code","text")})
# pick with a slot verb: each place its own choices; pair; num out of range; dict/None arg choices; save/restore
G.kind("tk_p",P.Controls(verbs=[P.Verb("free","release",on="slot",label="F",fx="free"),
  P.Verb("mute","care",on="slot",label="M",arg=P.ArgSpec.pick(lambda c:[c.slot]),do=lambda *a:None)],
  tabs={"held":[P.Wd.button("free")]+[P.Wd.button("mute",label="C%d"%i,w="m%d"%i,arg=i) for i in range(3)]}),slots=3)
W=G.World("tk_p")
for s in range(3):
    v=P.values(W.H,W.hive,W.dev,s,"held",W.H.devices); print("place",s,[v["m%d"%i]["en"] for i in range(3)])
# never a pass with a hook that raises
box=[0]
def boom(c): raise RuntimeError("x")
G.kind("tk_r",P.Controls(verbs=[P.Verb("mute","sabotage",label="M",arg=P.ArgSpec.pick(boom),tab="tamper",do=lambda *a:None)],tabs={"tamper":[P.Wd.button("mute",w="m0",label="C",arg=1)]}))
W=G.World("tk_r"); print("raising pick",P.values(W.H,W.hive,W.dev,0,"tamper",W.H.devices)["m0"])

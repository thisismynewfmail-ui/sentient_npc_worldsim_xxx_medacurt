import sys; sys.path[:0]=["/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/tree","/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/tree/tests"]
import test_hollow_controls_fuzz as FZ
from sentient.items import items as I
W=FZ.Walker("galvanic",5,witness=False); conn=FZ.Conn("x")
for key in ("chitin_plate","hive_sigil"): W.H.s.player.inv.add(I.make(key,1))
for v in ("cover","lay","closec","lift","free"):
    e=FZ.view(W,conn,W.dev,0,"held"); print(v, sorted(e,key=str))
    if (v,0) in e: print(FZ.act(W,conn,W.dev,v,0,e[(v,0)],None,1))
    print(W.dev["proc"]["s"][0])
    m=[x for c,x in W.H.s.sent if x.get("t")=="hdev_open"][-1]; print(m["vals"].get("seq.bridge"), m["vals"].get("seq.out"))

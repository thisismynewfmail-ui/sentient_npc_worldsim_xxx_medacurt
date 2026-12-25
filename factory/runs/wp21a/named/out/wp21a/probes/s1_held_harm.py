"""S1 still sees harm done by a held key: tk_lab's held verbs made to lengthen her session (a) as the key comes up, (b) as it goes
down; the panel's own monitor put out of the way (it would undo and count it).  Both must be caught; the control must not."""
import os, sys, collections
sys.argv=["x","--kind","tk_lab"]; os.environ.setdefault("FUZZ_SEED","12345")
sys.path[:0]=[os.getcwd(), os.path.join(os.getcwd(),"tests")]
import test_hollow_controls_fuzz as F
F.stand_ins()
real=F.go
def run(where):
    def go(W,conn,**m):
        r=real(W,conn,**m)
        if m.get("t")=="hdev_act" and m.get("ph")==where:
            for nid in W.hive["devices"][W.dev["id"]]["occ"]:
                sm=W.H.s.npcs.index.get(nid) if nid else None
                n=W.H.s.npcs.active.get(nid) if nid else None
                if sm: sm["taken"]["end_t"]=(sm["taken"].get("end_t") or W.H.now())+90.0
                if n is not None: n.d["ahold"]["end_t"]=(n.d["ahold"].get("end_t") or W.H.now())+90.0
        return r
    F.go=go; bad=[]
    seed=F.run_seed("tk_lab")
    for i in range(12): bad+=F.walk("tk_lab",seed+i,stats=collections.Counter())
    ms=[b for b in bad if b.startswith("I-MS")]
    print(where,"->",len(ms),"caught",ms[:2])
for w in (None and "x","up","down"): run(w or "nothing")

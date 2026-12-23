"""The panel gate with the women who come to a Bloom in play: her tonic 48 h ago (the suites put in rested women, whose visit is 0.2 h)."""
import os,sys,runpy
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
argv=sys.argv[:]; sys.argv=sys.argv[:1]
import test_hollow_controls_fuzz as FZ
old=FZ.hold_with_clock
def hold(H,hive,dev,w,slot,**k):
    if dev.get("kind")=="bloom":
        import random
        m={"t":H.now()-48*50.0,"n":0,"last":None,"bar":False}
        w.d.setdefault("med",{})["mob"]=dict(m)
        sm=H.s.npcs.index.get(w.id)
        if isinstance(sm,dict): sm.setdefault("med",{})["mob"]=dict(m)
    r=old(H,hive,dev,w,slot,**k)
    if dev.get('kind')=='bloom':
        from sentient.hollow import devices as D
        D.KINDS['bloom'].proc(dev)['fl']=[1.0,0.4,0.0,0.0,0.0]
    return r
FZ.hold_with_clock=hold
sys.argv=argv
runpy.run_path("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/panel/gate.py",run_name="__main__")

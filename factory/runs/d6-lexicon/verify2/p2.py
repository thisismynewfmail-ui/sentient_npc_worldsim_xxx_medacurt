import sys,os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../verify/probe1.py")).read().split('@P_("P1')[0])
@P_("woken")
def _():
    for act in (True,False):
        b=bed(mind=True); b.equip(); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(6); print("before",b.dev["proc"]["n"])
        for i in range(20): h.body.consciousness=0.05; h.body.unconscious=True; b.run(1)
        o=b.dev["proc"]
        if act: b.act("water")
        print("same proc",o is b.dev["proc"]); h.body.consciousness=1.0; h.body.unconscious=False; b.run(12); print("woken n",b.dev["proc"]["n"])
@P_("proc junk through real beats, near and far")
def _():
    for j in ("x",[1],7,None):
        for near in (True,False):
            b=bed(mind=False); h=b.put("rested") ; b.run(2)
            if not near: b.away()
            b.dev["proc"]=j; b.run(3); print(repr(j),near,type(b.dev["proc"]).__name__, b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["horn"])
@P_("out of world unconscious sm")
def _():
    from sentient.hollow import background as BG
    import inspect; s=inspect.getsource(BG.occ_of); print(s[:2500])
@P_("rest/salt/plug in one: order of messages, rest then plug then restart; ease")
def _():
    b=bed(mind=False); b.equip(); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(3)
    print(b.act("rest").ok, b.snap(h)); b.run(20); print(b.dev["st"],b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["word"]); b.run(32); print(b.snap(h),b.dev["proc"]["n"]); print(b.act("plug").ok,b.snap(h)); b.do("restart"); b.run(3); print(b.snap(h),b.dev["st"])
    b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; h.set(hoarse=.61); b.run(3); print("above cap",b.snap(h),b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["word"],b.dev["proc"].get("n"))

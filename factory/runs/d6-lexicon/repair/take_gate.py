"""tests/test_hollow_panel_kind.py --kind lexicon with goods in its hive's hoard and a load laid: is `take` offered then?"""
import sys,runpy,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
sys.argv=["tests/test_hollow_panel_kind.py","--kind","lexicon"]
import test_hollow_controls_fuzz as FZ
from sentient.hollow import logistics as LG
w0=FZ.Walker.__init__
def init(self,kind,seed,witness=True):
    w0(self,kind,seed,witness)
    if kind=="lexicon":
        LG.hoard_add(self.hive,[{"k":k,"n":1,"owner":"wA"} for k in ("bread","iron_knife","bandage","gem_ruby")*5],"haul"); self.dev.setdefault("proc",{})["load"]=12
        self.advance(1.0)
FZ.Walker.__init__=init
sys.argv=["tests/test_hollow_panel_kind.py","--kind","lexicon"]
runpy.run_path("tests/test_hollow_panel_kind.py",run_name="__main__")

"""test_hollow_creative with every write to a hive's alarm traced while the creative I-ALARM pair runs"""
import sys,os,runpy,traceback
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
from sentient.hollow import manager as M
cls=next(c for c in vars(M).values() if isinstance(c,type) and hasattr(c,"_hive_beat")); b=cls._hive_beat
class D(dict):
    def __setitem__(s,k,v):
        if k=="alarm":
            try: o=float(s.get("alarm") or 0)
            except Exception: o=0
            if v>o+1e-6:
                st=traceback.extract_stack()[:-1]
                print("ALARM %.3f->%.3f"%(o,v)," < ".join("%s:%d %s"%(os.path.basename(f.filename),f.lineno,f.name) for f in reversed(st[-6:])),flush=True)
        dict.__setitem__(s,k,v)
def beat(self,hive,*a,**kw):
    if type(hive) is dict:
        for k,h in list(self.hives.items()) if isinstance(getattr(self,"hives",None),dict) else []:
            if h is hive: hive=D(h); self.hives[k]=hive
    return b(self,hive,*a,**kw)
cls._hive_beat=beat
sys.argv=["tests/test_hollow_creative.py"]+sys.argv[1:]
runpy.run_path("tests/test_hollow_creative.py",run_name="__main__")

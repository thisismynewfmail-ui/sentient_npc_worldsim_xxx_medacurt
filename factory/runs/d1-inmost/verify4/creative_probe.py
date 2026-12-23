"""runs test_hollow_creative with a count of every call into the Heart's own code (outside import) and the hives' generation"""
import sys,os,runpy,atexit,collections
R=os.getcwd(); sys.path[:0]=[R,R+"/tests"]
from sentient.hollow import devices, dev_inmost as I, manager as M
cnt=collections.Counter(); hv=set()
for k,f in list(vars(I.Inmost).items()):
    if callable(f) and not k.startswith("__") and type(f).__name__=="function":
        def w(f=f,k=k):
            def g(*a,**kw):
                cnt[k]+=1; return f(*a,**kw)
            return g
        setattr(I.Inmost,k,w())
b=M.HollowManager._hive_beat if hasattr(M,"HollowManager") else None
cls=next(c for c in vars(M).values() if isinstance(c,type) and hasattr(c,"_hive_beat")); b=cls._hive_beat
def beat(self,hive,*a,**kw):
    hv.add((hive.get("gen"),hive.get("v"),tuple(sorted({d["kind"] for d in hive.get("devices",[]) if isinstance(d,dict)})) if isinstance(hive.get("devices"),list) else str(type(hive.get("devices")))))
    return b(self,hive,*a,**kw)
cls._hive_beat=beat
atexit.register(lambda: print("PROBE inmost calls",dict(cnt),"hives",hv,flush=True))
sys.argv=["tests/test_hollow_creative.py"]+sys.argv[1:]
runpy.run_path("tests/test_hollow_creative.py",run_name="__main__")

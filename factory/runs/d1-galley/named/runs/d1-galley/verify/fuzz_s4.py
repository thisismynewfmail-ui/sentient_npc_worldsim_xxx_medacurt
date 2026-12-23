import os,sys,runpy
R=os.getcwd(); sys.path[:0]=[R,os.path.join(R,"tests")]
from sentient.hollow import economy as E
def _fail(H,hive,d,now):
    pw=hive["eco"]["power"]; pw["failed"][d]=True; pw["fail_t"][d]=round(now,1); pw["band"][d]="failed"; pw["bank"][d]=min(pw["bank"][d],E.FAIL_AT-1e-3)
E._fail=_fail
p=os.path.join(R,"tests/test_hollow_controls_fuzz.py"); sys.argv=[p]+sys.argv[1:]
runpy.run_path(p,run_name="__main__")

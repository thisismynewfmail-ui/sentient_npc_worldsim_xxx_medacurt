import sys,os,runpy
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
from sentient.hollow import economy as E
def _fail(H,hive,d,now):
    pw=hive["eco"]["power"]; pw["failed"][d]=True; pw["bank"][d]=0.0; pw["band"][d]="failed"; pw["fail_t"][d]=round(now,1)
E._fail=_fail
sys.argv=["tests/test_hollow_controls_fuzz.py"]+sys.argv[1:]
runpy.run_path("tests/test_hollow_controls_fuzz.py",run_name="__main__")

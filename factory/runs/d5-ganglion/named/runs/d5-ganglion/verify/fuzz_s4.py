import sys, os, runpy
sys.dont_write_bytecode=True
r=os.getcwd(); sys.path[:0]=[r+"/tests",r]
from sentient.hollow import economy as ECO
if not hasattr(ECO,"_fail"):
    def _fail(H,hive,d,now):     # the old _fail's marks (7500940b^), the dark moves left to the beat
        pw=hive["eco"]["power"]; pw["failed"][d]=True; pw["fail_t"][d]=round(now,1); pw["band"][d]="failed"; pw["bank"][d]=min(pw["bank"][d],0.0)
    ECO._fail=_fail
sys.argv=[r+"/tests/test_hollow_controls_fuzz.py"]+sys.argv[1:]
runpy.run_path(sys.argv[0],run_name="__main__")

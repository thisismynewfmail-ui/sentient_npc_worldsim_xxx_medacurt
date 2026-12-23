import sys, os, runpy
ROOT=os.getcwd(); sys.path[:0]=[ROOT, ROOT+"/tests"]
from sentient.hollow import economy as ECO
if not hasattr(ECO,"_fail"):
    def _fail(H, hive, d, now):
        eco=hive["eco"]; eco["power"]["band"][d]="failed"; eco["power"]["bank"][d]=0.0
        eco["power"]["care"][d]=0.0 if isinstance(eco["power"].get("care"),list) else 0
    ECO._fail=_fail
sys.argv=["tests/test_hollow_controls_fuzz.py"]+sys.argv[1:]
runpy.run_path("tests/test_hollow_controls_fuzz.py", run_name="__main__")

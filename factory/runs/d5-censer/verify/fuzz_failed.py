"""The controls fuzz with the missing economy._fail given (the band, bank and fail time set in the ledger), so S4's failed-deck part runs."""
import sys, os, runpy
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
from sentient.hollow import economy as ECO
def _fail(H, hive, d, now):
    p=hive["eco"]["power"]
    p["band"][d]="failed"; p["bank"][d]=0.0
    for k in ("failed",):
        if k in p and isinstance(p[k],list): p[k][d]=True
    for k in ("fail_t",):
        if k in p and isinstance(p[k],list): p[k][d]=now
ECO._fail=_fail
sys.argv=["test_hollow_controls_fuzz.py"]+sys.argv[1:]
runpy.run_path(os.path.join(R,"tests","test_hollow_controls_fuzz.py"), run_name="__main__")

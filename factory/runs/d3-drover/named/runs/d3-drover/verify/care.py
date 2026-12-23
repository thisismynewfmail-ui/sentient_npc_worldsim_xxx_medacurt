import sys,runpy
T=sys.argv[1]; sys.path[:0]=[T+"/tests",T]
from sentient.hollow import economy as ECO
def _fail(H,hive,d,now):
    try:
        b=hive["eco"]["bank"]; 
        if isinstance(b,(list,dict)): b[d]=0.0
        print("     (deck %d bank set to 0)"%(d+1))
    except Exception as e: print("emulation:",repr(e))
ECO._fail=_fail
sys.argv=[T+"/tests/test_hollow_controls_fuzz.py","--kinds","drover","--skip","S0,S1,S2,S3,S5"]+sys.argv[2:]
runpy.run_path(sys.argv[0],run_name="__main__")

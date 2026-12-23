import sys,os
sys.path[:0]=[os.getcwd()+"/tests",os.getcwd()]
from sentient.hollow import economy as ECO
def _fail(H,hive,d,now):
    pw=hive["eco"]["power"]; pw["bank"][d]=0.0; pw["band"][d]=pw["band"][d]*0; pw["failed"][d]=True; pw["fail_t"][d]=round(now,1)
    H.devices.power_fail(hive,[x for x in hive["devices"].values() if x.get("deck",1)==d+1 and any(x.get("occ") or ())])
if not hasattr(ECO,"_fail"): ECO._fail=_fail
import test_hollow_controls_fuzz as T
sys.exit(T.main() if hasattr(T,"main") else 0)

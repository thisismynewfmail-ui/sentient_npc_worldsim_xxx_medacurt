"""the controls fuzz with economy._fail given back (the suite calls a name the economy no longer has)"""
import sys, runpy
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d1-lung-server"
sys.path[:0]=[ROOT,ROOT+"/tests"]
from sentient.hollow import economy as E
def _fail(H,hive,d,now):
    pw=hive["eco"]["power"]; pw["failed"][d]=True; pw["fail_t"][d]=round(now,1); pw["band"][d]="failed"; pw["bank"][d]=0.0
E._fail=_fail
sys.argv=[ROOT+"/tests/test_hollow_controls_fuzz.py"]+sys.argv[1:]
runpy.run_path(sys.argv[0],run_name="__main__")

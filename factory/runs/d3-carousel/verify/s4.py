# S4 of the controls fuzz with a stand-in for the removed economy._fail (a deck failed: its band set, its devices let go)
import sys, runpy
V="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-d3-carousel-server"
sys.path[:0]=[V+"/tests",V]
from sentient.hollow import economy as ECO, kindspec as KS
def _fail(H,hive,i,now):
    pw=hive["eco"]["power"]; pw["bank"][i]=0.0; pw["band"][i]="failed"
    H.devices.power_fail(hive,[d for d in hive["devices"].values() if int(d.get("deck",1))==i+1 and (KS.SPECS.get(d["kind"]) or {}).get("needs_power")])
ECO._fail=_fail
sys.argv=["test_hollow_controls_fuzz.py","--unit","--kinds","carousel"]
runpy.run_path(V+"/tests/test_hollow_controls_fuzz.py",run_name="__main__")

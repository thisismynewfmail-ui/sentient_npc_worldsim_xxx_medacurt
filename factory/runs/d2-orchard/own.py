import sys,os,traceback
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/orchard-scratch"
sys.dont_write_bytecode=True
sys.path[:0]=[W,W+"/tests"]
import kinds as K
from sentient.hollow import devices as D
D.load_kinds()
import importlib
print([x for x in dir(K) if "tx" in x.lower() or x[0].isupper()][:40])
m=importlib.import_module("kinds.orchard")
Ctx=K.Ctx
import inspect;print(inspect.signature(Ctx))
c=Ctx("orchard",int(os.environ.get("SEED","7")))
try: m.checks(c)
except Exception: traceback.print_exc()
bad=0
for ok,w in c.results:
    print("ok  " if ok else "FAIL",w); bad+=not ok
from sentient.core import errors
print("bad",bad)

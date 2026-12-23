import sys
ROOT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-lung"
sys.path[:0]=[ROOT,ROOT+"/tests"]
import test_hollow_kind as TK
from kinds import lung as T
ctx=TK.Run("lung",int(sys.argv[1]),verbose=False).ctx()
print("far %.2f"%T._session(ctx,1,out=True)[1])
for nm,k in (("calm",{}),("one tied",dict(angry=1,tied=.7)),("six tied",dict(angry=6,tied=.7)),("one",dict(angry=1))):
    o=[T._session(ctx,s,**k) for s in range(int(sys.argv[2]))]
    print(nm,"stut",[x[0] for x in o],"rh",["%.2f"%x[1] for x in o],"share",["%.3f"%x[2] for x in o],flush=True)

import sys, json, copy, math, random
E='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d5-consoler'
sys.path[:0]=[E+"/tests",E]
import kinds as K
from kinds import *
from sentient.core import errors
import importlib
C=importlib.import_module("kinds.consoler")
seed=int(sys.argv[1]) if len(sys.argv)>1 else 5150
def sec(t): print("\n== "+t)
def ctx(): return K.Ctx("consoler",seed)
import time, statistics as S
with K.as_live("consoler"):
    x=ctx(); k=x.k; b=x.bed(mind=False); h=b.put("rested",fear=.9); C._kin_voice(b,h); b.run(20)
    n=[0]; f0=type(k).vals
    def cnt(self,*a): n[0]+=1; return f0(self,*a)
    for tab in ("held","machine","hive","tamper","looks"):
        def one():
            t=time.process_time(); 
            for _ in range(100): P.values(b.H,b.hive,b.dev,0,tab,D=b.D)
            return (time.process_time()-t)*10
        v=[one() for _ in range(9)]
        type(k).vals=cnt; n[0]=0; P.values(b.H,b.hive,b.dev,0,tab,D=b.D); type(k).vals=f0
        print(tab,"cpu ms median %.3f min %.3f"%(S.median(v),min(v)),"vals() calls a pass",n[0])
    t=time.process_time(); [k.vals(b.H,b.hive,b.dev,0,h.n,h.sm) for _ in range(1000)]; print("one vals() ms %.3f"%(time.process_time()-t))

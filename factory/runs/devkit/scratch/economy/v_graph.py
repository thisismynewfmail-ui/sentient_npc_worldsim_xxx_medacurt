import sys
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path[:0]=[W,W+"/tests"]; sys.dont_write_bytecode=True
from sentient.hollow import kindspec as KS, economy as ECO
import test_hollow_economy as T
def fmt(k,f,r):
    v=(KS.field(k,f,2) or {}).get(r); return "%s %s"%(k,("%g"%v) if isinstance(v,(int,float)) else v)
for r in KS.LINES+KS.STOCKS+KS.KNOWLEDGE:
    mk=[k for k in KS.BLOCK_ORDER if r in (KS.field(k,"makes",2) or {})]
    et=[k for k in KS.BLOCK_ORDER if r in (KS.field(k,"eats",2) or {})]
    st=[k for k in KS.BLOCK_ORDER if r in (KS.field(k,"stores",2) or {})]
    ml=[k for k in KS.BLOCK_ORDER if r in (KS.field(k,"mult",2) or ())]
    print("%-12s M[%s] E[%s] S[%s]%s P=%s R=%s"%(r,", ".join(fmt(k,"makes",r) for k in mk),", ".join(fmt(k,"eats",r) for k in et),", ".join(fmt(k,"stores",r) for k in st)," mult[%s]"%",".join(ml) if ml else "",T.PRODUCERS.get(r),T.READERS.get(r)))
print("fallbacks",T.SMALL_FALLBACK)

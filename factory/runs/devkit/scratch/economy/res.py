import sys
sys.path.insert(0,"/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next")
from sentient.hollow import kindspec as K, logistics as LG, economy as E
print("LINES",K.LINES); print("STOCKS",K.STOCKS); print("KNOWLEDGE",K.KNOWLEDGE); print("RESOURCES",len(K.RESOURCES),K.RESOURCES)
print("both", set(K.STOCKS)&set(K.KNOWLEDGE)); print("RIDES",LG.RIDES)
print("BANDS",K.BANDS,"DOCTRINES",K.DOCTRINES)
print("store_kinds",K.store_kinds(2),"recovery",K.recovery_for(None,2))

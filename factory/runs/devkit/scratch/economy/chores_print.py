import sys, json
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path.insert(0,W)
from sentient.hollow import kindspec as K, economy as E, devices as D
D.load_kinds()
for k in K.BLOCK_ORDER:
    r=K.SPECS[k]
    print("==",k,"live",r["live"],"slots",r["slots"],"holds",r["holds"],"draw",K.field(k,"draw",2),"idle",K.field(k,"idle",2),"np",K.field(k,"needs_power",2),"shed",K.field(k,"shed",2),"heat",K.field(k,"heat",2),"care",r["care"])
    print("   makes",K.field(k,"makes",2),"eats",K.field(k,"eats",2),"stores",K.field(k,"stores",2),"mult",K.field(k,"mult",2),"tray",K.field(k,"tray",2))
    print("   session",K.field(k,"session",2),"med",json.dumps(K.field(k,"med",2)))
    print("   exit",json.dumps(K.field(k,"exit",2))[:600])
    print("   entry",json.dumps(K.field(k,"entry",2))[:300],"stops",json.dumps(K.field(k,"stops",2))[:200],"fit",json.dumps(K.field(k,"fit",2)))
    print("   doctrine",K.field(k,"doctrine",2),"hooks",K.field(k,"hooks",2),"recovery",K.field(k,"recovery",2))
    print("   verbs",K.field(k,"verbs",2),"effects",K.field(k,"effects",2))
    for c in K.chores_for(k,2): print("      chore",{a:b for a,b in c.items() if b not in (None,{}) })

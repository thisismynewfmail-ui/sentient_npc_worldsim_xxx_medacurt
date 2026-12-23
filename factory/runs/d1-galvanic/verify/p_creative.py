import sys,os; sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tests")
import tests.kinds as K
Ctx=[v for k,v in vars(K).items() if isinstance(v,type) and hasattr(v,'bed')][0]
c=Ctx("galvanic",seed=7)
from sentient.hollow import alarm as AL
for hid in (0,1):
    b=c.bed(mind=False); w=b.fill("rested"); b.run(5)
    s=b.H.s; s.player.gamemode="creative" if hid else "survival"; s.player.creative=bool(hid); s.player.mode="creative" if hid else "survival"
    print("hidden",AL.player_hidden(s) if hasattr(AL,"player_hidden") else None); a=b.hive["alarm"]; sb=len(b.hive.get("sabotage") or ()); r=b.act("open"); print(r.code,"alarm",a,b.hive["alarm"],"sab",sb,len(b.hive.get("sabotage") or ()))

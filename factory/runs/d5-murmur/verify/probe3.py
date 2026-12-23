import sys,os; R=os.getcwd(); sys.path[:0]=[R+"/tests",R]
import kinds as K
from sentient.hollow import dev_murmur as M
c=K.Ctx("murmur",3)
for gm in ("survival","creative"):
    b=c.bed(mind=False); h=b.put("rested"); b.run(5); b.H.s.player.gamemode=gm
    print(gm,"before",b.open_chores()); b.act("cut",arg=2); print("   after cut",b.open_chores()); b.run(140); print("   140 s",b.open_chores()); print("   service",b.do("service"),b.dev["st"]["cut"],M.cut_bits(b.hive,b.dev))
# the rumour and the far listeners' leftover phrases at session end
b=c.bed(mind=False,near=False); h=b.put("rested"); b.H  # words said against words heard
o=b.put("rested",dev=b.device("frame",deck=1),out=True); o.sm["soc"]={"h":.4}; h.ah.update(hope=1.,silence=0.)
b.run(149,every=120); print("hope after a 149 s session, 120 s beats:",o.sm["soc"]["h"],"phrases",b.dev["st"]["ph"])

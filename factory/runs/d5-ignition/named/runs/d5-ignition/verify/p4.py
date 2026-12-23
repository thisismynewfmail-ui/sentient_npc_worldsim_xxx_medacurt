import sys,os
R=os.getcwd(); sys.path[:0]=[R+"/tests",R]; sys.dont_write_bytecode=True
import kinds as K
from kinds import D,ECO,KS,P
b=K.Ctx("ignition",777).bed(mind=False); hs=b.fill("calm"); b.unit("wright"); b.run(20)
print("restart spec",b.chores().get("restart"))
print(b.act("override")); b.run(3)
print("open",sorted(c if isinstance(c,str) else c["job"] for c in b.open_chores()),"running",ECO.running(b.dev), "standing",[h.held for h in hs])
b.run(150); print("3 gh later",sorted(c if isinstance(c,str) else c["job"] for c in b.open_chores()),ECO.running(b.dev),[h.held for h in hs])

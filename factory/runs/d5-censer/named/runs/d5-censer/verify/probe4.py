import sys, os
R=os.getcwd(); sys.path[:0]=[R, os.path.join(R,"tests")]
import kinds as K
from kinds import censer as T
from sentient.hollow import dev_censer as DC, economy as ECO, panel_text as PT, devices as D
ctx=K.Ctx("censer",5); k=ctx.k
print("class describe:",repr(k.describe)[:80]); print("panel describe:",repr(PT.describe("censer",getattr(k,"describe",""))))
bed=ctx.bed(); p=bed.panel()
for m in p.sent if hasattr(p,'sent') else bed.sent:
    if isinstance(m,dict) and "describe" in m: print("message describe:",repr(m["describe"])[:120]); break

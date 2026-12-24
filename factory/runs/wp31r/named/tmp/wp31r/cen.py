import sys; sys.path[:0]=["tests","."]
import kinds as K
from kinds import ECO,GH
from kinds import censer as C
import sentient.hollow.kindspec as KS
print("reaches", getattr(ECO,"reaches",None))
ctx=K.Ctx("censer",7)
with K.as_live("censer"):
    bed=ctx.bed(); C.loud(bed) if hasattr(C,"loud") else None
    print("holds",bed.holds)
    for i in range(12):
        bed.run(20); d=bed.dev
        print(round(bed.now-bed.t0), bed.line("calm"), ECO.rate(bed.hive,d), {k:v for k,v in d["st"].items()}, d.get("deck"), ECO.running(d))

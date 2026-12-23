import sys; sys.path[:0]=["tests","."]
import kinds as K
from sentient.hollow import dev_thorn as TH
GH,DAY=50.,1200.
# four doses from a full glass, one second at a time: how many land; and what the panel says at the last
bed=K.Ctx("thorn",4242,reach=None).bed(mind=False); bed.dev["proc"]["ch"]=4; got=[]
for i in range(4):
    her=bed.put("rested"); bed.dev["proc"]["s"][0]["lk"]=[.99,.99]
    bed.run(38); w=bed.panel(0,"held").vals.get("word"); need=bed.dev["proc"]["s"][0]["w"]
    bed.run(250); got.append((bool((her.med.get("dose") or {}).get("n")),bed.dev["proc"]["ch"],round(need,1),w)); bed.let_out(her,"freed") if her.ah else None
print(*got,sep="\n")

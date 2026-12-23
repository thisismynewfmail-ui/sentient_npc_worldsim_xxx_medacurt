import sys; sys.path.insert(0,'.')
from sentient.hollow import kindspec as K, hive_gen2 as G
from sentient.hollow.hive2.table import DOCTRINES
from sentient.items import items as I
off={k for k in K.SPECS if not K.live(k)}
print("off",len(off))
for doc in DOCTRINES:
    for size in ("small","medium","large"):
        p=G.build_hive2(11,doc,size,blocks=False)
        dk={d["kind"] for d in p["devices"]}; rk={r["kind"] for r in p["reserved"]}
        print(doc,size,len(p["devices"]),len(p["reserved"]),"live-in-reserved",rk-off,"stub-built",dk&off,"missing",set(K.SPECS)-dk-rk)

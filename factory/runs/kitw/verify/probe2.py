import sys, random
sys.path[:0]=[".","tests"]
import test_hollow_minds2 as T
CM=T.CM; T.strand_kind(); K=T.KIND
# near-full memory: what a day of a machine leaves, by the free places she had
for free in (0,1,2,5,10,30):
    H=T.fresh_cm_world(5); n,dev,k=T.held(H,"a",K,2); mem=n.mind.mem
    n.mind.mem.items[:]=[m for m in mem.items if "hollow" in m["tags"]]
    while len(mem.items)<mem.CAP-free: n.mind.remember(H.now(),"life","mine %d"%len(mem.items),None,"home",.5,.5)
    CM.remember(H,n,"IMPORTANT: they read my town out of my head",-.9,.95)
    for i in range(12): H.s.clock.t+=60; CM.remember(H,n,"small thing %d"%i,-.2,.3)
    t=T.texts_of(n); print("free",free,"-> kept",len(t),"entry",any("put me in" in x for x in t),"important",any("IMPORTANT" in x for x in t))
# a life memory made while she is over the cap
H=T.fresh_cm_world(5); n,dev,k=T.held(H,"b",K,2); mem=n.mind.mem
while len(mem.items)<mem.CAP: n.mind.remember(H.now(),"life","mine %d"%len(mem.items),None,"home",.8,1.)
CM.remember(H,n,"x",-.3,.3); a=len(mem.items); n.mind.remember(H.now(),"talk","hello",None,None,.1,.2); print("items",a,"->",len(mem.items),"CAP attr leaked:", "CAP" in mem.__dict__, len(mem.by_id))

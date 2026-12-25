import sys, os
sys.path[:0]=[os.getcwd(), os.getcwd()+"/tests"]
import kinds, kinds.shelfward as K
cx=kinds.Ctx("shelfward", seed=1) if 0 else None
class C:
    kind="shelfward"; results=[]
    def node(self, js, data):
        data["folk"]=folk; self.R=kinds.Ctx.node(self,js,data); return self.R
    def check(self, ok, what): self.results.append(1); print(("ok   " if ok else "FAIL ")+what[:900])
for folk in (True, False):
    print("=== folk", folk); c=C(); K._room(c); R=c.R
    from collections import defaultdict
    d=defaultdict(lambda:[9,9,9,-9,-9,-9])
    for h,look,mode,slot,box in R["room"]:
        for part,b in box.items():
            if part=="hair" : continue
            g="lie" if mode in("doze","endure") else "despair" if mode=="despair" else "sit" if mode=="hum" else "walk" if mode=="walk" else "bar"
            e=d[(h,g,part)]
            for i in range(3): e[i]=min(e[i],b[i]); e[i+3]=max(e[i+3],b[i+3])
    if "-v" in sys.argv:
        for k in sorted(d): 
            if k[0]!=1.67 or "-a" in sys.argv: print(k, " ".join("%6.3f"%x for x in d[k]))
    for h,look,mode,slot,far in R["grip"]:
        if mode in("watch","call","talk","struggle") and look in ("slim","broad"): print(h,look,mode,slot,[round(x,3) for x in far])
    print("bare", sorted([(round(x[4],3),x[0],x[1],x[2]) for x in R["bare"]],reverse=True)[:8])

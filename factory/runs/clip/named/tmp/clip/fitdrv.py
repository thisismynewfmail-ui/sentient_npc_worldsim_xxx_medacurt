import sys, json, os
root=os.getcwd(); sys.path.insert(0, root+"/tests"); sys.path.insert(0, root)
import test_hollow_people as T
keys=sys.argv[1].split(",")
r=T.fit_run("node", keys)
json.dump(r, open(sys.argv[2],"w"))
for k,v in r.items():
    if not v or v.get("err"): print(k, v); continue
    for s,seat in enumerate(v["seats"]):
        print("==",k,"seat",s,seat["moments"],seat["points"],v["errors"][:2])
        for q,x in seat["hits"][:14]: print("  %5.1f cm %-55s n=%s at %s %s %s"%(x["v"]*100,q,x.get("n"),x["at"],x["where"],"FAULT" if x["v"]>T.fit_limit(q) else ""))
        for q,x in seat["cloth"][:8]: print("  cloth %-50s n=%d (%.2f of the limit) at %s %s"%(q,x["n"],x["n"]*v["h"]**2/(0.32e-4*seat["moments"]),x["at"],x["where"]))

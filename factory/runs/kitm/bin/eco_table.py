"""eco_table.py <eco json> - the tables of together.md"""
import json,sys,collections
r=json.load(open("/tmp/claude-0/s/700943689241/scratchpad/factory/out/kitm/"+sys.argv[1]))
mn=lambda x:min(x) if isinstance(x,list) else x
print("| hive | devices | women | held at the end of day 1/2/3/6 | decks' bands end of day 1/2/3/6 | lines under 0.1 at the end | stocks empty | a far beat, CPU ms p50/p95/max |\n|---|---|---|---|---|---|---|---|")
for k,v in r.items():
    n=len(v["whs"]); q=lambda d: min(n-1,int(d*4)-1)
    held=[v["whs"][q(d)].get("dev",0) for d in (1,2,3,6)]; b=["/".join(v["bands"][min(len(v["bands"])-1,q(d))]) for d in (1,2,3,6)]
    print("|",k,"|",v["devices"],"|",v["women"][1],"|",held,"|","; ".join(b),"|",", ".join(x for x in v["lines"][-1] if mn(v["lines"][-1][x])<.1),"|",", ".join(x for x in v["stocks"][-1] if v["stocks"][-1][x]<.05),"|","%s/%s/%s"%tuple(v["cpu"][1:]),"|")
S=collections.defaultdict(list); D1=collections.defaultdict(list)
for k,v in r.items():
    for x,s in v["slots"].items():
        if s: S[x].append(v["staff"].get(x,0)); D1[x].append(v["day_staff"][0].get(x,0)/60/s)
print("\nstaffing day 1 (mean share of the places taken; six days)"); 
for x in sorted(D1,key=lambda x:-sum(D1[x])/len(D1[x])): print("%s %.2f (%.2f)%s"%(x,sum(D1[x])/len(D1[x]),sum(S[x])/len(S[x])," never in %d of %d"%(sum(1 for a in S[x] if not a),len(S[x])) if not all(S[x]) else ""),end="; ")
c=collections.Counter()
for v in r.values(): c.update({k.split("/")[0]:0 for k in v.get("released",{})}); [c.update({k.split("/")[0]:n}) for k,n in v.get("released",{}).items()]
print("\nreleased:",c,"put back:",sum(v.get("caught",0) for v in r.values()))

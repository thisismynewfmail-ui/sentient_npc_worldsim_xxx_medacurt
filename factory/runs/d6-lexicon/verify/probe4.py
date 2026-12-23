import sys,os
exec(open(os.path.dirname(os.path.abspath(__file__))+"/probe1.py").read().split('@P_("P1')[0])
for sc,st in ((1,1),(20,1),(20,10),(60,3),(60,30),(200,10)):
    b=bed(mind=False); b.away(); h=b.put("rested"); calls=[]
    o=b.k.tick
    def t(H,hive,dev,slot,n,ah,dtc,now,o=o): calls.append((round(dtc,2),round(now,1))); return o(H,hive,dev,slot,n,ah,dtc,now)
    b.k.tick=t
    try: b.run(100,scale=float(sc),step=float(st))
    finally: del b.k.tick
    print(sc,st,"ticks",len(calls),"sum dtc",sum(c[0] for c in calls),"hoarse",h.med["hoarse"],"held",h.held,"ease",h.ah and h.ah.get("ease"),"energy",round(h.body.energy,2),"end",h.ah and h.ah.get("end_t"),b.now, calls[:4], h.ah and h.ah.keys())

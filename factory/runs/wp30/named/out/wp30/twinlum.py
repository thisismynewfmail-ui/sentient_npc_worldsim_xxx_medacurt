"""the twins' lumen: who made it, who used it: twinlum.py <seed>"""
import sys,os,collections,json
sys.path[:0]=[os.getcwd(),"tests"]
import test_hollow_factory_world as T
real=T.a_day
def a_day(run,books,hours,where=None,scale=T.FAST):
    H=run.H; books=list(books); n=[len(b.rows) for b in books]
    s0={h:json.loads(json.dumps(H.hives[h]["eco"]["stats"])) for h in H.hives}
    occ={h:collections.Counter() for h in H.hives}; k=[0]
    q=books[0].sample
    def smp():
        k[0]+=1
        for h,v in H.hives.items():
            for d in v["devices"].values(): occ[h][d["kind"]]+=sum(1 for o in d.get("occ") or () if o)
        return q()
    books[0].sample=smp
    out=real(run,books,hours,where,scale); books[0].sample=q
    print("DAY where",where)
    for h,v in H.hives.items():
        s=v["eco"]["stats"]
        diff={g:{r:round(x-(s0[h].get(g) or {}).get(r,0),1) for r,x in (s.get(g) or {}).items() if r in("lumen","gel","serum","plates","silk","haem","ichor")} for g in("made","used","spill")}
        print("  ",h,v["size"],v["doctrine"],"stock",round(v["eco"]["stock"].get("lumen",0),1),diff,"mean occ",{a:round(b/max(1,k[0]),1) for a,b in occ[h].items() if b},"bank",[round(b,2) for b in v["eco"]["power"]["bank"]])
    sys.stdout.flush(); return out
T.a_day=a_day
T.world(int(sys.argv[1]))

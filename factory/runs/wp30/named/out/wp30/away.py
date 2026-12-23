"""Three founded hives in the real game, nobody near, N game days: do they live? away.py <seed> <days> <v1|all>"""
import sys,os,time,tempfile,shutil,random,math,collections
sys.path[:0]=[os.getcwd(),"tests"]
import test_hollow_factory_world as T
from sentient.core import errors
from sentient.hollow import economy as ECO
def main():
    seed,days,live=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    T.only_live(live); data=tempfile.mkdtemp(prefix="away_"); run=T.Run(data).new(seed); s=run.s; H=run.H
    run.around(s.player.pos[0],s.player.pos[2],2); run.ticks(20)
    towns=sorted((t for t in s.towns if not t.get("destroyed")),key=lambda t:math.hypot(t["x"]-s.player.pos[0],t["z"]-s.player.pos[2]))
    h=next((h for h in (H.found_hive(t,random.Random(seed+j),"labor","small") for j,t in enumerate(towns[:14])) if h),None)
    hs=[h]+[x for x in (T.beside(run,h,"large","harvest",seed+100),T.beside(run,h,"medium","choir",seed+200)) if x]
    off=T.aside(H); s.player.pos=list(off) if off else [h["x"]+3000.0,120.0,h["z"]]
    bs=[T.Ledger(H,h) for h in hs]
    for q in range(days*2):
        T.a_day(run,bs,12.0,None)
        for b,h in zip(bs,hs):
            v=ECO.view(h); occ=collections.Counter(d["kind"] for d in h["devices"].values() for o in d.get("occ") or () if o)
            print((q+1)*12,h["id"],b.line()[:170],dict(occ),{k:round(x,1) for k,x in v["stock"].items() if k in("lumen","haem","gel","silk","food","bloom")},"fb",list(v["fb"]),"bad",{k:len(x) for k,x in b.bad.items()},flush=True)
    print("errors",errors.counts()); run.unload(); shutil.rmtree(data,ignore_errors=True)
if __name__=="__main__":
    import multiprocessing; multiprocessing.freeze_support(); main()

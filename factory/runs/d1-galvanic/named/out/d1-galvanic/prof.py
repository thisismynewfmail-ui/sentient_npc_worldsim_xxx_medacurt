import sys,time; sys.path[:0]=["."," tests".strip()]
import cProfile,pstats
from kinds import *
import kinds as K
from sentient.hollow import panel as P, dev_galvanic as G
class C: pass
import test_hollow_kind as T
def own(ctx):
    b=K.__dict__ and None
import tests.kinds.galvanic as TG
def checks(ctx):
    bed=TG.full(ctx)[0]; H,hive,dev=bed.H,bed.hive,bed.dev
    for t in ("held","machine","hive"):
        best=9
        for _ in range(9):
            t0=time.process_time()
            for _ in range(40): P.values(H,hive,dev,0,t,H.devices)
            best=min(best,(time.process_time()-t0)/40*1e3)
        print("PASS",t,round(best,3))
    p=cProfile.Profile(); p.enable()
    for _ in range(400): P.values(H,hive,dev,0,"machine",H.devices)
    p.disable(); pstats.Stats(p).sort_stats("tottime").print_stats(14)
    ctx.check(True,"x"); return ctx.results
import importlib
m=importlib.import_module("kinds.galvanic"); m.checks=checks
sys.argv=["test_hollow_kind.py","--kind","galvanic","--only","OWN"]
sys.exit(T.main() if hasattr(T,"main") else 0)

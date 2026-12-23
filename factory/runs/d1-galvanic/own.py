import sys, importlib, time
T=sys.argv[1] if len(sys.argv)>1 else "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic/tree"
sys.path[:0]=[T, T+"/tests"]
import tests.kinds as K, inspect
from sentient.hollow import devices as D; D.load_kinds()
m=importlib.import_module("tests.kinds.galvanic")
print(inspect.signature(K.Ctx.__init__) if hasattr(K,"Ctx") else [x for x in dir(K) if 'C' in x])
ctx=K.Ctx("galvanic", seed=3); t=time.process_time()
import traceback
for f in (m.the_weakest_sets_it,m.taper_and_shunt,m.one_step_or_many,m.solidarity,m.refusal,m.the_cushions,m.pile_and_battery,m.two_ways_out,m.opened,m.hands,m.never_in_her):
    try: f(ctx)
    except Exception: traceback.print_exc(limit=-3); ctx.results.append((False,f.__name__+" CRASHED"))
for r in ctx.results: print("ok  " if r[0] else "FAIL", r[1])
print("%.1f s"%(time.process_time()-t))

import sys; X='/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-throatway/tree'
sys.path[:0]=[X,X+'/tests']
import importlib,time,traceback
import kinds
from sentient.hollow import devices as D
D.load_kinds() if not D.KINDS.get('throatway') else None
m=importlib.import_module('kinds.throatway')
from sentient.core import errors
for seed in map(int,sys.argv[1:] or [1]):
    c=kinds.Ctx('throatway',seed); t=time.process_time()
    try: m.checks(c)
    except Exception: traceback.print_exc()
    bad=[w for ok,w in c.results if not ok]
    print(seed,len(c.results),'checks',len(bad),'fail %.1fs'%(time.process_time()-t)); [print('  FAIL',b) for b in bad]

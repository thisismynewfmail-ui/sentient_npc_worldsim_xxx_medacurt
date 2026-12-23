"""tests/kinds/lexicon.py on the draft, with the per-kind library of fp/wp31r."""
import sys, types, os, importlib.util, time, json
BASE="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/"
sys.path.insert(0,BASE+"devkit/demo/mind")
from mount import mount
WT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon"
DR=BASE+"d6-lexicon/draft"
mount("lexicon",tree=WT,draft=DR)
src=open(BASE+"d6-lexicon/kinds_init_preview.py").read()
src=src.replace("os.path.dirname(os.path.abspath(__file__))","%r"%(WT+"/tests/kinds")) if False else src
m=types.ModuleType("kinds"); m.__file__=WT+"/tests/kinds/__init__.py"; m.__path__=[DR+"/tests/kinds"]
sys.modules["kinds"]=m
exec(compile(src,m.__file__,"exec"),m.__dict__)
import subprocess
m._SPECS.update(json.loads(subprocess.check_output(["git","-C",WT,"show","fp/wp31r:tests/kinds/specs.json"])))
spec=importlib.util.spec_from_file_location("kinds.lexicon",DR+"/tests/kinds/lexicon.py"); own=importlib.util.module_from_spec(spec); spec.loader.exec_module(own)
if __name__=="__main__":
    ctx=m.Ctx("lexicon",seed=int(os.environ.get("FUZZ_SEED","1")))
    t=time.process_time()
    try:
        own.checks(ctx)
    finally:
        for ok,w in ctx.results: print(("ok   " if ok else "FAIL ")+w)
        print("cpu %.2f"%(time.process_time()-t))
        from sentient.core import errors
        print("errors", getattr(errors,"counts",None) or getattr(errors,"COUNTS",None))
    sys.exit(0 if all(ok for ok,_ in ctx.results) else 1)

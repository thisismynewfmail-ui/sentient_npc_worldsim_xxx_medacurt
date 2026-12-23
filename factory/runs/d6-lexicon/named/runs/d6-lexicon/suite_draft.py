"""Any suite of the tree, run on the draft: suite_draft.py <tests/x.py> [args]"""
import sys, runpy, os
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind")
from mount import mount
WT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon"
DR="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/draft"
mount("lexicon",tree=WT,draft=DR)
from sentient.hollow import kindspec as K
if os.environ.get("LIVE"):
    import sentient.hollow.kspec.lexicon as R; R.ROW["live"]=True; K.SPECS["lexicon"]["live"]=True
sys.argv=sys.argv[1:]
runpy.run_path(os.path.join(WT,sys.argv[0]),run_name="__main__")

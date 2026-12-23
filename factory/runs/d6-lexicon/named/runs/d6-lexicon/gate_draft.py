"""The handbook's panel gate, on the draft files."""
import sys, runpy
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind")
from mount import mount
WT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon"
mount("lexicon",tree=WT,draft="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/draft")
G="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/panel/gate.py"
sys.argv=[G,"--kind","lexicon","--tree",WT]+sys.argv[1:]
runpy.run_path(G,run_name="__main__")

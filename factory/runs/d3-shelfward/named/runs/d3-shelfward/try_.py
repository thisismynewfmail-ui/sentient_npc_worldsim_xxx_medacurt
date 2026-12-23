import sys,os
F="/tmp/claude-0/s/700943689241/scratchpad/factory/runs"
sys.path.insert(0,F+"/devkit/demo/mind")
from mount import mount
TREE=os.environ.get("TREE","/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward")
M=mount("shelfward",tree=TREE,draft=F+"/d3-shelfward/draft")

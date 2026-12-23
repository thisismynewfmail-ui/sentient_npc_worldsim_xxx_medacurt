import sys; sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind')
from mount import mount
WT='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-throatway'
def go(): return mount('throatway', tree=WT, draft='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-throatway/draft')
if __name__=='__main__':
    m=go(); print(m['kindspec'].SPECS['throatway']['block'], m['dev'])

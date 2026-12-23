import sys; sys.path.insert(0,'/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind')
from mount import mount
TREE='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-mindseye'
import os; sys.path[:0]=[TREE]
from sentient.items import items as I
if not I.get('design_slate'): I.item("design_slate","Design Slate","misc",stack=8,value=10.0,sprite=I.spr("gem","#e0f0ff","#a0a8b0"),tags=["hollow"])
m=mount("mindseye",tree=TREE,draft=os.path.join(os.path.dirname(os.path.abspath(__file__)),'draft'))
if __name__=="__main__":
    from sentient.hollow import devices as DV, panel as P
    DV.load_kinds(); print(DV.KINDS['mindseye'].verbs, m['dev'].Mindseye._pv2.effects)

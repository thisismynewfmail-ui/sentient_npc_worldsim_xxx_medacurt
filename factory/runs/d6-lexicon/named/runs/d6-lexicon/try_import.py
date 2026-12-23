import sys
sys.path.insert(0,"/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind")
from mount import mount
WT="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon"
m=mount("lexicon",tree=WT,draft="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon/draft")
print({k:bool(v) for k,v in m.items()})
import json
from sentient.hollow import panel as P, devices as DV
print(DV.KINDS["lexicon"].controls is not None)
S=P.struct(P.compiled("lexicon"),1,None); print("spec bytes",len(json.dumps(S.public)), S.tabs)

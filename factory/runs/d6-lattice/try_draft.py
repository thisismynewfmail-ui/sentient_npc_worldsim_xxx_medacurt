"""Loads the draft folder over the worktree through the real loaders (nothing is written into the tree).
    python3 -B try_draft.py [--strict]      --strict: a temporary copy with live=True, so every STRICT field is checked"""
import os, shutil, sys, traceback
F='/tmp/claude-0/s/700943689241/scratchpad/factory'; W='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lattice'; D=F+'/runs/d6-lattice/draft'
if '--strict' in sys.argv:
    T=F+'/tmp/d6-lattice-strict'; shutil.rmtree(T, ignore_errors=True); shutil.copytree(D,T)
    p=T+'/sentient/hollow/kspec/lattice.py'; s=open(p).read(); open(p,'w').write(s.replace('live=False','live=True')); D=T
sys.path[:0]=[F+'/runs/devkit/demo/mind', W]
try:
    from mount import mount
    m=mount('lattice', tree=W, draft=D); print('mounted', sorted(m)[:20])
    from sentient.hollow import devices as DV
    k=DV.KINDS['lattice']; print('registered', k.kind, k.slots, [round(v,2) for v in k.body_at({'a':[7,-25,-9],'f':1,'fp':[8,-23,-12,13,-21,-7]},3)[0]])
except Exception:
    traceback.print_exc(limit=-3)

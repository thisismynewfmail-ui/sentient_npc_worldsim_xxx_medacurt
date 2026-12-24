#!/bin/bash
# a frozen copy of the worktree as it is now: freeze.sh <tag>  -> $O2/tree_<tag> (probes and long runs read it; the worktree may be edited)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2; T=$F/out/wp18-rv/fix2/tree_$1
rm -rf "$T"; mkdir -p "$T/web"; cp -r $W/web/js "$T/web/js"; cp -r $W/tests "$T/tests"; rm -rf "$T/tests/__pycache__"
ln -s $W/web/lib "$T/web/lib"; ln -s $W/sentient "$T/sentient"; ln -s $W/tools "$T/tools"; echo "$T"

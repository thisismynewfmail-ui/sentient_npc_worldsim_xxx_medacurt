H=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees
for f in $(cat $H/runs/d2-orchard/allow.txt); do cp $W/fp-d2-orchard/$f $W/orchard-scratch/$f; done

H=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d2-orchard; cd $W
$H/plan/bin/hrun d2-orchard ${LANE:-light} 900 $H/runs/devkit/demo/panel/gate.py --kind orchard --tree $W "$@" | tail -1; grep -v "^ok\|^  *ok" $(ls -t $H/runs/d2-orchard/logs/*gate.log | head -1) | cut -c1-260 | tail -40

H=/tmp/claude-0/s/700943689241/scratchpad/factory; D=$H/runs/d2-orchard; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/orchard-scratch
$H/plan/bin/hrun d2-orchard light 300 $H/runs/devkit/demo/look/check_fit.py ${1:-orchard} --repo $PWD --modes ${2:-rest,refuse:1,despair:0:1} > /dev/null; tail -n +4 $(ls -t $D/logs/*check_fit*|head -1)|cut -c1-200

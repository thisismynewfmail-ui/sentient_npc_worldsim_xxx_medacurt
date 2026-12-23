#!/bin/bash
# the suites that went red on a wall-clock check, again (three times each), the load noted
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 || exit 2
for i in 1 2 3; do
  for x in tests/test_hollow_registry.py; do
    echo "load $(cut -d' ' -f1-3 /proc/loadavg) mode $1" >> $P/chain_retime.out
    $H wp13-rv $1 300 $x >> $P/chain_retime.out 2>&1
  done
done
echo done >> $P/chain_retime.out

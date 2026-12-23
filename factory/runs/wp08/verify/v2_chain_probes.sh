#!/bin/bash
# after the mg test_hollow rerun frees heavy01: the world probe on fp/wp08 (v1 hive) and on r2/mg (after MG1: a v2 hive)
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
V=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/verify
while ! grep -q DONE $V/v2_mg_test_hollow_2.txt 2>/dev/null; do sleep 5; done
: > $V/v2_probe_world.txt
(cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp08 && $H wp08-v heavy 1800 $V/v2_probe_world.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp08 991) >> $V/v2_probe_world.txt 2>&1
echo DONE >> $V/v2_probe_world.txt
: > $V/v2_probe_world_mg.txt
(cd /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp08-v/r2/mg && $H wp08-v heavy 1800 $V/v2_probe_world.py /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp08-v/r2/mg 991) >> $V/v2_probe_world_mg.txt 2>&1
echo DONE >> $V/v2_probe_world_mg.txt

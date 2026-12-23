cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp31s
for s in test_hive_gen test_hive_gen2 test_hollow_people test_hollow_safety test_hollow_growth test_hollow_background; do /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp31s-v heavy 1800 tests/$s.py > /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp31s/verify/$s.out 2>&1; echo "$s rc $?"; done

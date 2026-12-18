#!/bin/bash
# WP-08 repair round: the verifier's world probe (a real v1 hive's gallery, the player's far stand, minors) on fp/wp08, after chain B
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/repair
while ! grep -q "^end" $R/chain_b.txt 2>/dev/null; do sleep 5; done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp08 || exit 2
echo "start $(date -Is) head $(git rev-parse --short HEAD)"
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp08 heavy 1800 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/verify/v2_probe_world.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp08 991
echo "end $(date -Is)"

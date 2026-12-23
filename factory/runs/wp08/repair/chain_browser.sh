#!/bin/bash
# WP-08 repair round: test_display_stand with its browser part, after chain A (one world suite of ours at a time)
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp08/repair
while ! grep -q "^end" $R/chain_a.txt 2>/dev/null; do sleep 5; done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp08 || exit 2
echo "start $(date -Is) head $(git rev-parse --short HEAD)"
/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp08 browser 3600 tests/test_display_stand.py
echo "end $(date -Is)"

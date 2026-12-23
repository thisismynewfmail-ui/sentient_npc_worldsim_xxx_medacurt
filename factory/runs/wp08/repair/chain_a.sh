#!/bin/bash
# WP-08 repair round: the display stand suite (server part) and test_hollow, one after the other (hrun picks the lane)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp08 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
echo "start $(date -Is) head $(git rev-parse --short HEAD)"
$H wp08 heavy 3000 tests/test_display_stand.py --no-browser
$H wp08 heavy 1500 tests/test_hollow.py
echo "end $(date -Is)"

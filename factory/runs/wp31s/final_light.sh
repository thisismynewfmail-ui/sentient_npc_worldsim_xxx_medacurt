#!/bin/bash
# the short acceptance suites of WP-31's first half on the worktree as it is now, one lane slot for the three
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s; export PYTHONDONTWRITEBYTECODE=1
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp31s; echo "tree $(git rev-parse --short HEAD) $(git status --short | wc -l) changed"
for w in test_hollow_registry test_hive_v1_pin test_hollow_words; do
  python3 -B tests/$w.py > $S/final_$w.log 2>&1; echo "== $w: rc=$?"; grep "^FAIL\|Traceback" $S/final_$w.log | cut -c1-500 | head -12; tail -1 $S/final_$w.log | cut -c1-200
done

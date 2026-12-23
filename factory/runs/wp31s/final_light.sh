#!/bin/bash
# the short acceptance suites of WP-31's first half on the worktree as it is now, one lane slot for all
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s; export PYTHONDONTWRITEBYTECODE=1
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp31s; echo "tree $(git rev-parse --short HEAD) $(git status --short | wc -l) changed"
for w in test_hollow_registry test_hive_v1_pin test_hollow_words test_hollow_devices test_hollow_factory_client "test_hud --no-browser" "test_hive_gen2 --quick"; do
  set -- $w; w=$1; shift; t0=$(date +%s); python3 -B tests/$w.py "$@" > $S/final_$w.log 2>&1; rc=$?
  echo "== $w $*: rc=$rc, $(( $(date +%s) - t0 )) s"; grep "^FAIL\|Traceback" $S/final_$w.log | cut -c1-500 | head -12; tail -1 $S/final_$w.log | cut -c1-200
done
# would the registry suite notice?  mistakes made in a scratch copy of this very tree
C=$S/snap/mut_$(git rev-parse --short HEAD); [ -e $C ] || { mkdir -p $C; git archive HEAD | tar -x -C $C; }
echo "== mutants"; python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp31s/mutants.py $C; echo "== mutants: rc=$?"

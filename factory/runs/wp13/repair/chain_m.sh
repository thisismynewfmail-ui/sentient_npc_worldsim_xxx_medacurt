#!/bin/bash
# the merged tree (fp/wp13 into the factory tip, uncommitted merge in a scratch worktree): the world suites it touches
cd /tmp/claude-0/s/700943689241/scratchpad/wp13r_merge || exit 2
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
OUT=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/repair/chain_m.out
: > $OUT
echo "merged factory $(git rev-parse --short HEAD) + fp/wp13 $(git rev-parse --short MERGE_HEAD)" >> $OUT
for t in tests/test_hollow_saves.py tests/test_hollow.py tests/test_hollow_safety.py; do
  $HR wp13-rm heavy 2400 $t >> $OUT 2>&1
done
echo DONE >> $OUT

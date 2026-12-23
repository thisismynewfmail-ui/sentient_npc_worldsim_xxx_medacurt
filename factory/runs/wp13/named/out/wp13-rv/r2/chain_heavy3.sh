#!/bin/bash
# after chain_heavy2: the old save with the hand-off applied (scratch copy)
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
until grep -q "^done2" $P/chain_heavy2.out; do sleep 5; done
cd $P/ho && $H wp13-rv heavy 1200 tests/test_hollow_saves.py
echo done3

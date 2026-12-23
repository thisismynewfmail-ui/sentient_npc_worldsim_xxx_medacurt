#!/bin/bash
# wait for chain w20a to finish, then make the v1 save at 2ace123 (its hrun then tries lane 01 first)
while ! grep -q "== chain w20a done" /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/chain_w20a.txt 2>/dev/null; do sleep 5; done
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13/m0 && /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp13 heavy 1800 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13/mk_save/make_save_v1.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13/mk_save/data

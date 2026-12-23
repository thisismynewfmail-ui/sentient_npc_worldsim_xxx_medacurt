#!/bin/bash
# the measuring at the light lane's priority (nice 12, any core), then at the timed lane's own
nice -n 12 taskset -c 0-3 python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/fix2/f5_compare.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/tree_f3b
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/fix2/f5_compare.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/tree_f3b

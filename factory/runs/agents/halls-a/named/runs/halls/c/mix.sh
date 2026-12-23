#!/bin/bash
# mix.sh: OUT=<web folder to make>: see mix.py
F=/tmp/claude-0/s/700943689241/scratchpad/factory; python3 -B $F/runs/halls/c/mix.py ${OUT:-$F/out/halls-c/web}

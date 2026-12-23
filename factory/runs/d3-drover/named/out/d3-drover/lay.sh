#!/bin/bash
# lays the drafts over the scratch tree
F=/tmp/claude-0/s/700943689241/scratchpad/factory; cp -r $F/runs/d3-drover/draft/. $F/out/d3-drover/tree/
sed -i "s/live=False/live=True/" $F/out/d3-drover/tree/sentient/hollow/kspec/drover.py

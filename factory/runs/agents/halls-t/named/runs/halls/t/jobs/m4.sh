#!/bin/bash
# the whole test on a tree with A, B, C, ways1's rails and ways3's racks merged (scratch folder; nobody has made this merge yet)
export PYTHONDONTWRITEBYTECODE=1; cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/merged_tree
python3 -B tests/test_hollow_halls.py | grep -v "^ok   the judge, .*: \(head\|part\|body\|device\|reach\)" | cut -c1-700; echo "== test rc ${PIPESTATUS[0]}"

#!/bin/bash
# static.sh: the verifier's text checks on the committed pages, one after another (run from the worktree's root)
export PYTHONDONTWRITEBYTECODE=1
V=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/docz/verify
echo "HEAD $(git rev-parse --short HEAD), docs changed in the tree: $(git status --short docs | wc -l)"
bad=0
for c in "r9.py" "links.py ." "spans.py" "scan.py ." "idents.py" "dotted.py"; do
  echo "=== $c"
  python3 -B $V/$c; rc=$?
  echo "--- rc=$rc"; [ $rc = 0 ] || bad=1
done
exit $bad

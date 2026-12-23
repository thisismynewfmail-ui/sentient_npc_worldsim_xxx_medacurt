#!/bin/bash
# A scratch export of this branch (with its uncommitted work) and every device builder's own seven files from his branch laid
# over the stubs: my shared suites against the real rows.  live_tree.sh <new dir> [all]   (all: every row set live)
# The directory must not exist yet: nothing is ever removed here.
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp31s
O=${1:?a new directory}; [ -e "$O" ] && { echo "$O exists already"; exit 1; }
mkdir -p "$O"
cd "$W" || exit 1
git archive HEAD | tar -x -C "$O"
git diff --name-only HEAD | while read -r f; do cp "$W/$f" "$O/$f"; done
for r in $(git for-each-ref --format='%(refname:short)' refs/remotes/origin | grep -E 'wip/d[1-6]-[a-z]+$' | grep -v notes); do
  k=${r##*-}
  for f in sentient/hollow/kspec/$k.py sentient/hollow/klines/$k.py tests/kinds/$k.py sentient/hollow/dev_$k.py \
           web/js/hollow/kind_$k.js web/js/hollow/pose_$k.js docs/hollow-kinds/$k.md; do
    if git cat-file -e "$r:$f" 2>/dev/null; then git show "$r:$f" > "$O/$f"; fi
  done
done
if [ "$2" = all ]; then sed -i -E 's/\blive=False\b/live=True/' "$O"/sentient/hollow/kspec/*.py; fi
grep -lE "live=True" "$O"/sentient/hollow/kspec/*.py | wc -l

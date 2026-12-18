#!/bin/bash
# stage web/js (+ hollow) of a worktree into a scratch dir (outside the repo) with 'three' rewritten to the repo's module
set -e
WT=$1; OUT=$2
rm -rf "$OUT"; mkdir -p "$OUT/js/hollow"
THREE="file://$WT/web/lib/three.module.min.js"
for f in "$WT"/web/js/*.js; do sed "s#from 'three'#from '$THREE'#" "$f" > "$OUT/js/$(basename "$f")"; done
for f in "$WT"/web/js/hollow/*.js; do sed "s#from 'three'#from '$THREE'#" "$f" > "$OUT/js/hollow/$(basename "$f")"; done
echo '{"type": "module"}' > "$OUT/package.json"

#!/bin/bash
# stage web/js (+ hollow) of a worktree into a scratch dir as .mjs with imports rewritten (as test_hollow_people does)
set -e
WT=$1; OUT=$2
rm -rf "$OUT"; mkdir -p "$OUT/hollow"
THREE="file://$WT/web/lib/three.module.min.js"
for sub in "" "hollow"; do
  for f in "$WT"/web/js/$sub/*.js; do
    b=$(basename "$f" .js)
    sed -e "s#from 'three'#from '$THREE'#" -e "s#from '\./hollow/\([a-z_]*\)\.js'#from './hollow/\1.mjs'#g" -e "s#from '\(\.\.\?\)/\([a-z_]*\)\.js'#from '\1/\2.mjs'#g" "$f" > "$OUT/$sub/$b.mjs"
  done
done
echo '{"type": "module"}' > "$OUT/package.json"

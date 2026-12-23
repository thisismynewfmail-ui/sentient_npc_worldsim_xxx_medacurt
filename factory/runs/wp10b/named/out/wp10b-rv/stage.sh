#!/bin/bash
# stage.sh <commit> <name>: git-archive web/ of a commit into trees/<name>, and stage js with 'three' rewritten into stages/<name>
set -e
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp10b-rv
R=/home/user/sentient_npc_worldsim_xxx_medacurt
T=$O/trees/$2; ST=$O/stages/$2
rm -rf "$T" "$ST"; mkdir -p "$T" "$ST/js/hollow"
git -C $R archive $1 web tools tests | tar -x -C "$T"
THREE="file://$T/web/lib/three.module.min.js"
for f in "$T"/web/js/*.js; do sed "s#from 'three'#from '$THREE'#" "$f" > "$ST/js/$(basename "$f")"; done
for f in "$T"/web/js/hollow/*.js; do sed "s#from 'three'#from '$THREE'#" "$f" > "$ST/js/hollow/$(basename "$f")"; done
echo '{"type": "module"}' > "$ST/package.json"

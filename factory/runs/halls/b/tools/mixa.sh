#!/bin/bash
# mixa.sh : a web folder for MY pictures (never in the patch): A's surfaces and mood (art-h1, as they stand now), C's great spaces (art-h3) and my halls on top
F=/tmp/claude-0/s/700943689241/scratchpad/factory; R=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; O=$F/out/halls-b/mixa/web
mkdir -p $O/js/hollow
for f in $R/art-h1/web/*; do b=$(basename $f); [ $b = js ] || [ -e $O/$b ] || ln -s $f $O/$b; done
if [ "$1" != mine ]; then
  cp $R/art-h1/web/js/*.js $O/js/; for f in $R/art-h1/web/js/hollow/*.js; do b=$(basename $f); case $b in halls*|index.js) ;; *) cp $f $O/js/hollow/;; esac; done
  python3 -B - $R/art-h1/web/js/hollow/index.js $O/js/hollow/index.js <<'P'
import sys
s=open(sys.argv[1]).read()
if 'halls.js' not in s:
    a="import { Conduits } from './conduits.js';\n"; assert a in s; s=s.replace(a,a+"import { Halls } from './halls.js';\n",1)
    a="    this.conduits = this._make(() => new Conduits(game, this));\n"; assert a in s; s=s.replace(a,a+"    this.halls = this._make(() => new Halls(game, this));\n",1)
    a="this.conduits, this.standins"; assert a in s; s=s.replace(a,"this.conduits, this.halls, this.standins",1)
open(sys.argv[2],'w').write(s)
P
  [ -f $R/art-h3/web/js/hollow/halls_great.js ] && cp $R/art-h3/web/js/hollow/halls_great.js $O/js/hollow/
fi
cp $R/art-h2/web/js/hollow/halls*.js $O/js/hollow/
python3 -B $F/runs/halls/b/tools/matter.py $O/js/hollow/bmat.js $O/js/hollow/bmat.js || exit 1
for f in $O/js/world.js $O/js/hollow/*.js; do node --check $f || exit 1; done
node $F/runs/halls/b/tools/imports.mjs $O || { [ "${TRY:-0}" -ge 4 ] && exit 1; sleep 20; TRY=$((${TRY:-0}+1)) exec bash $0 "$@"; }

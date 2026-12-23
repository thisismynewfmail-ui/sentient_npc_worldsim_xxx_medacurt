#!/bin/bash
# next_parse.sh [base] : every file that differs from base (default HEAD, index and worktree) in factory-next must parse; run from anywhere
R=/home/user/sentient_npc_worldsim_xxx_medacurt; W=$R/.claude/worktrees/factory-next; cd $W; b=${1:-HEAD}; bad=0
T=$(mktemp -d /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/parse.XXXX)
for f in $(git diff --name-only --diff-filter=AMR $b); do
  case $f in
    *.py) python3 -B - "$f" <<'PY' || bad=1
import ast,sys
try: ast.parse(open(sys.argv[1],encoding="utf-8").read(), sys.argv[1])
except Exception as e: print("DOES NOT PARSE", sys.argv[1], e); sys.exit(1)
PY
    ;;
    *.js|*.mjs) cp "$f" $T/x.mjs; node --check $T/x.mjs > $T/out 2>&1 || { echo "DOES NOT PARSE $f: $(grep -m1 Error $T/out)"; bad=1; };;
    *.json) python3 -B -c "import json,sys; json.load(open(sys.argv[1]))" "$f" || { echo "DOES NOT PARSE $f"; bad=1; };;
  esac
done
grep -rln '^<<<<<<< \|^>>>>>>> ' $(git diff --name-only --diff-filter=AMR $b) 2>/dev/null | sed 's/^/CONFLICT MARK in /' | grep . && bad=1
rm -rf $T; exit $bad

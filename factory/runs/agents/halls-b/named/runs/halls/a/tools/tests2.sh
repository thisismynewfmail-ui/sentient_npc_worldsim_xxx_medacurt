#!/bin/bash
# tests.sh <web name> <test> ...   the repository's tests against a snapshot of the web folder (snap.sh), so that editing can go on: every other folder is linked
F=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$F/out/halls-a; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h1
N=$1; D=$O/wt_$1; shift; mkdir -p $D
for e in $W/* ; do b=$(basename $e); [ $b = web ] || [ -e $D/$b ] || ln -s $e $D/$b; done
[ -e $D/web ] || ln -s $O/web_${D##*wt_}/web $D/web
export PYTHONDONTWRITEBYTECODE=1
cd $D
for t in "$@"; do a=$(date +%s); timeout ${TMO:-700} python3 -B tests/$t.py > $O/test_${N}_$t.log 2>&1; rc=$?; echo "$t rc=$rc $(( $(date +%s) - a ))s ok=$(grep -c '^ok' $O/test_${N}_$t.log) fail=$(grep -c '^FAIL' $O/test_${N}_$t.log)"; grep '^FAIL' $O/test_${N}_$t.log | head -8 | cut -c1-400; [ $rc != 0 ] && tail -4 $O/test_${N}_$t.log | cut -c1-400; done

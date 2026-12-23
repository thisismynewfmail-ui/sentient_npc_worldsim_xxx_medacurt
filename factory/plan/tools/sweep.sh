#!/bin/bash
# sweep.sh <sha> <workers> <list file> : run the suites of a list (lines: <suite[+arg]> <class> <timeout>) on a detached checkout of <sha>,
# <workers> at a time and in the list's order; results out/coord/next/<sha>/<suite>.log (last line rc=N; a suite with a result is left alone:
# start it again after a break and it goes on).  Its own programs only; nothing else is started.
R=/home/user/sentient_npc_worldsim_xxx_medacurt; F=/tmp/claude-0/s/700943689241/scratchpad/factory
S=$(git -C $R rev-parse --short "$1"); W=$R/.claude/worktrees/next-$S; O=$F/out/coord/next/$S; mkdir -p $O
[ -d $W ] || git -C $R worktree add -q --detach $W $S || exit 1
one() { s=$1; c=$2; t=$3; W=$4; O=$5; F=$6; [ "$(tail -n 1 $O/$s.log 2>/dev/null | cut -c1-3)" = "rc=" ] && exit 0
  f=tests/${s%%+*}.py; a=""; case $s in *+*) a=$(echo "${s#*+}" | tr '+' ' ');; esac
  cd $W && { PYTHONDONTWRITEBYTECODE=1 $F/plan/bin/hrun coord $c $t $f $a > $O/$s.log 2>&1; echo "rc=$?" >> $O/$s.log; }; }
export -f one
grep -v '^#' "$3" | while read -r s c t; do echo "$s $c $t $W $O $F"; done | xargs -P "$2" -L 1 bash -c 'one "$@"' _

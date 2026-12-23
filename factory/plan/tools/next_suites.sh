#!/bin/bash
# next_suites.sh <sha> <suite[:class[:timeout]]> ... : run suites on a detached checkout of factory-next at <sha>, each through hrun as package `coord`;
# results out/coord/next/<sha>/<suite>.log (last line: rc). The checkout (.claude/worktrees/next-<sha>) stays until `next_suites.sh clean <sha>`.
R=/home/user/sentient_npc_worldsim_xxx_medacurt; F=/tmp/claude-0/s/700943689241/scratchpad/factory
if [ "$1" = clean ]; then git -C $R worktree remove --force $R/.claude/worktrees/next-$2; exit; fi
[ -n "${2:-}" ] || { echo "usage: next_suites.sh <sha> <suite>..."; exit 2; }
S=$(git -C $R rev-parse --short "$1"); shift
W=$R/.claude/worktrees/next-$S; O=$F/out/coord/next/$S; mkdir -p $O
[ -d $W ] || git -C $R worktree add -q --detach $W $S || exit 1
for a in "$@"; do
  IFS=':' read s c t <<<"$a"; c=${c:-light}; t=${t:-1500}; f=tests/$s.py; args=""
  case $s in *+*) args=$(echo "${s#*+}" | tr '+' ' '); s0=${s%%+*}; f=tests/$s0.py;; esac
  ( cd $W && PYTHONDONTWRITEBYTECODE=1 $F/plan/bin/hrun coord $c $t $f $args > $O/$s.log 2>&1; echo "rc=$?" >> $O/$s.log ) &
done
echo "$S: $# suites queued -> $O"; wait

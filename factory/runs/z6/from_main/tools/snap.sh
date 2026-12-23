#!/bin/bash
# snap.sh <n>: a frozen copy of the worktree's code (sentient, tests, tools, web) in out/z6/snap/<n>, so a queued run never sees an edit
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/z6; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-z6
d=$O/snap/$1; rm -rf "$d"; mkdir -p "$d"
for x in sentient tests tools; do rsync -a --exclude '__pycache__' --exclude '*.pyc' "$W/$x" "$d/" 2>/dev/null || cp -a "$W/$x" "$d/"; done
echo "$d"

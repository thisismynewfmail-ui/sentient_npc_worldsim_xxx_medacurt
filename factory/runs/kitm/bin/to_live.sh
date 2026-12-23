#!/bin/bash
# to_live.sh - fp/kitm's working files into the trial tree (the suites as I have them now)
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees; cd $W/fp-kitm
for f in $( (git diff --name-only factory-next...HEAD; git diff --name-only; git diff --cached --name-only) | sort -u); do mkdir -p $W/live/$(dirname $f); cp $f $W/live/$f; done

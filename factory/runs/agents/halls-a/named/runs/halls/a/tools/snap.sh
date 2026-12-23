#!/bin/bash
# snap.sh <name>: a copy of the worktree's web folder as it is now, for a queued run (so later edits do not touch it) -> out/halls-a/web_<name>/web
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h1
rm -rf "$O/web_$1"; mkdir -p "$O/web_$1"; cp -r $W/web "$O/web_$1/web"; echo "$O/web_$1/web"

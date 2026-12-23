#!/bin/bash
# state.sh <name>: the worktree's changed files as they are now, kept as the state of one item (committed later in order)
set -eu
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits
D=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits/states/$1
rm -rf "$D"; mkdir -p "$D"
cd "$W"
{ git diff --name-only HEAD; git ls-files -o --exclude-standard; } | grep -v '\.pyc$' | sort -u > "$D/.files"
while read -r f; do mkdir -p "$D/$(dirname "$f")"; cp -p "$f" "$D/$f"; done < "$D/.files"
echo "$1: $(wc -l < "$D/.files") files"; cat "$D/.files"

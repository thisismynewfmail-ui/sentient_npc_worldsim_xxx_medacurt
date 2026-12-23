#!/bin/bash
# snap.sh <name> [commit]: the tree of a commit (or, without one, the working tree as it is) in out/kits/snap/<name>
set -eu
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits
D=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits/snap/$1
rm -rf "$D"; mkdir -p "$D"
if [ $# -gt 1 ]; then git -C "$W" archive "$2" | tar -x -C "$D"; git -C "$W" rev-parse --short "$2" > "$D/.snap"
else (cd "$W" && { git ls-files -z; git ls-files -z -o --exclude-standard; } | tar --null -T - -c --ignore-failed-read) | tar -x -C "$D"; echo "worktree $(date -u +%H:%M:%S)" > "$D/.snap"; fi
echo "$D"

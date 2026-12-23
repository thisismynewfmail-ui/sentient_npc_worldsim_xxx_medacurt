#!/bin/bash
# push_coord.sh "<message>" - snapshot of the coordinator's state, committed (signed) on top of the remote wip/coord head and pushed (never forced)
set -eu
S=${HRUN_S:-/tmp/claude-0/s/700943689241/scratchpad}; F=$S/factory; R=/home/user/sentient_npc_worldsim_xxx_medacurt
B=claude/bold-tesla-5qkxg2-wip/coord; OUT=$F/tmp/coord_snap; msg=${1:-"Coordinator state snapshot"}
bash "$F/plan/coord_snapshot.sh" "$OUT" 2>/dev/null
own=$(printf '%s%s' robotics co)       # (written in two halves: this file travels in the snapshot, too)
if grep -rIl "$own" "$OUT" | head -3 | grep .; then echo "the owner's address is in the snapshot: not pushed"; exit 1; fi
git -C "$R" fetch -q origin "+refs/heads/$B:refs/remotes/wip/coord"; parent=$(git -C "$R" rev-parse refs/remotes/wip/coord)
idx=$F/tmp/coord.idx; rm -f "$idx"
GIT_INDEX_FILE=$idx git --git-dir="$R/.git" --work-tree="$OUT" add -A . 
tree=$(GIT_INDEX_FILE=$idx git --git-dir="$R/.git" write-tree)
[ "$tree" = "$(git -C "$R" rev-parse "$parent^{tree}")" ] && { echo "nothing new"; exit 0; }
c=$(printf '%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx\n' "$msg" | git -C "$R" commit-tree -S "$tree" -p "$parent")
[ "$(git -C "$R" cat-file -p "$c" | grep -c '^gpgsig')" = 1 ] || { echo "unsigned: not pushed"; exit 1; }
git -C "$R" push -q origin "$c:refs/heads/$B" && echo "pushed ${c:0:7} on ${parent:0:7}"

#!/bin/bash
# ci.sh "<message>" files...
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1 || exit 2
m=$1; shift; git add -- "$@" || exit 1
printf '%s\n\n%s\n' "$m" "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKLS71AZcAyixTCzdqK" | git commit -q -F - || exit 1
git cat-file -p HEAD | grep -q '^gpgsig' && echo signed || echo UNSIGNED; git log --oneline -1; git status --short | head

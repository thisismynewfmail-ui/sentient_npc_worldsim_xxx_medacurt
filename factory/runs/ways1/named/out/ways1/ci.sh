#!/bin/bash
# ci.sh <file with subject+body> files... : signed commit
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways1
m=$1; shift; git add "$@"; { cat $m; echo; cat <<'T'
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKLS71AZcAyixTCzdqK
T
} > $m.full; git commit -q -F $m.full; git cat-file -p HEAD | grep -q '^gpgsig' && echo signed || echo UNSIGNED; git log --oneline -1; git status --short

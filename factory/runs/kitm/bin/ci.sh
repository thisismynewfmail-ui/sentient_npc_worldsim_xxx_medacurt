#!/bin/bash
# ci.sh <message-file> <paths...>
M=$1; shift; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kitm; git add "$@"
printf '\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKLjgRYFGwtw8PV6nH1\n' >> $M
git commit -q -F $M; git cat-file -p HEAD | grep -q '^gpgsig' && echo signed || echo UNSIGNED; git log --oneline -1; git status --short

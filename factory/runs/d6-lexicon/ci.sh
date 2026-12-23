#!/bin/bash
# ci.sh <message file> <paths...>: a signed commit of exactly these paths
m=$(realpath $1); shift; [ -s $m ] || exit 1; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon; git add -- "$@"
{ cat $m; printf '\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKM8zdWjrDd8mdkbX2x\n'; } > /tmp/lexmsg
git commit -q -F /tmp/lexmsg; git cat-file -p HEAD | grep -q '^gpgsig' && echo signed || echo UNSIGNED; git show --stat --oneline HEAD | tail -9

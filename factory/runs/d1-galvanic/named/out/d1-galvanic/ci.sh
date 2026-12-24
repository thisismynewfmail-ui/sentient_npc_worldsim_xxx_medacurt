#!/bin/bash
# ci.sh <message file>: a signed commit of what is staged
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galvanic
printf '%s\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKM8zdWjrDd8mdkbX2x\n' "$(cat $1)" | git commit -q -F - ; git cat-file -p HEAD | grep -c '^gpgsig'; git log --oneline -1; git status --short | head -5

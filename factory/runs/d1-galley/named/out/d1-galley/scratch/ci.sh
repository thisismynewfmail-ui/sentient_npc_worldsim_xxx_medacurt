#!/bin/bash
# ci.sh "subject" "body" files...
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galley
s=$1; b=$2; shift 2; git add -- "$@"
git commit -q -m "$s" -m "$b" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKLS71AZcAyixTCzdqK"
git cat-file -p HEAD | grep -q '^gpgsig' && echo "signed $(git log -1 --format='%h %s')" || echo UNSIGNED
git status --short | head

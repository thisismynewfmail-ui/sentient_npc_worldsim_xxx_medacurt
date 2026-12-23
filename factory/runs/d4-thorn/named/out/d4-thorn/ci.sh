#!/bin/bash
# ci.sh "subject" "body" path...   (explicit paths, signed or retried)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn
s="$1"; b="$2"; shift 2
git add -- "$@" && git commit -q -m "$s" -m "$b" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKKjYTpshxeWXmi2kvw" || exit 1
for i in 1 2 3; do git cat-file -p HEAD | grep -q '^gpgsig' && break; git commit -q --amend --no-edit; done
git cat-file -p HEAD | grep -q '^gpgsig' && echo SIGNED || echo UNSIGNED
git log --oneline -1

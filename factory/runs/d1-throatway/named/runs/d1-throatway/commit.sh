#!/bin/bash
# commit.sh "<message>" <paths...>: explicit paths, signed or nothing
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-throatway
m="$1"; shift; git add -- "$@"
git commit -q -m "$m

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01LFebKLjgRYFGwtw8PV6nH1" || exit 1
for i in 1 2 3; do git cat-file -p HEAD | grep -q '^gpgsig' && break; sleep 1; git commit -q --amend --no-edit; done
git cat-file -p HEAD | grep -q '^gpgsig' && echo "signed $(git log --oneline -1)" || echo UNSIGNED

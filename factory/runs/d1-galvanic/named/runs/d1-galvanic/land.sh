#!/bin/bash
# land.sh "<message file>" path...   : the named drafts into the worktree, one signed commit
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-galvanic; R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-galvanic
msg="$1"; shift; cd $W || exit 1
for p in "$@"; do cp "$R/draft/$p" "$W/$p"; git add -- "$p"; done
printf '%s\n\n%s\n%s\n' "$msg" "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" "Claude-Session: https://claude.ai/code/session_01LFebKM8zdWjrDd8mdkbX2x" > $R/msg.txt
git commit -q -F $R/msg.txt; git cat-file -p HEAD | grep -q '^gpgsig' || git commit -q --amend --no-edit -S
git cat-file -p HEAD | grep -c '^gpgsig'; git log --oneline -1; git status --short | head -3

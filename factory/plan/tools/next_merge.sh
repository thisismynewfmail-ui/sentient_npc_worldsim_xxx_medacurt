#!/bin/bash
# next_merge.sh <ref> "<name at sha for the title>" "<what it brings>" : merge <ref> into factory-next, but only when EVERY changed file parses
# (python: ast; js/mjs: node --check as a module), every commit is signed and nothing private is in the diff. Prints the new head; does not push.
R=/home/user/sentient_npc_worldsim_xxx_medacurt; F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=$R/.claude/worktrees/factory-next
P=robotics; set -u; ref=$1; name=$2; what=$3; cd $W || exit 1
[ -z "$(git status --porcelain | head -1)" ] || { echo "worktree not clean"; git status --short | head; exit 1; }
for c in $(git rev-list HEAD..$ref); do [ "$(git cat-file -p $c | grep -c '^gpgsig')" = 1 ] || { echo "UNSIGNED $c"; exit 1; }; done
[ "$(git diff HEAD...$ref | grep -c "${P}co")" = 0 ] || { echo "PRIVATE TEXT in the diff"; exit 1; }
git diff --name-only --diff-filter=A HEAD...$ref | grep -E '\.pyc$|__pycache__' && { echo "compiled files in the diff"; exit 1; }
git merge -q --no-ff --no-commit $ref 2>&1 | grep -v '^Auto-merging' | head -5
[ -z "$(git diff --name-only --diff-filter=U)" ] || python3 -B $F/plan/tools/resolve_kind.py
[ -z "$(git diff --name-only --diff-filter=U)" ] || { echo "CONFLICT in: $(git diff --name-only --diff-filter=U | tr '\n' ' ') (resolve by hand, then run next_parse.sh)"; exit 3; }
bash $F/plan/tools/next_parse.sh || { git merge --abort; echo "MERGE ABORTED: a file does not parse"; exit 2; }
printf "Preview: merge %s into factory-next (%s)\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKK8VZVKJ6Rwmz7rUdx\n" "$name" "$what" > $F/tmp/next_msg.txt
git commit -q -F $F/tmp/next_msg.txt && git log -1 --format='%h %s' | cut -c1-200; [ "$(git cat-file -p HEAD | grep -c '^gpgsig')" = 1 ] || echo "HEAD IS NOT SIGNED"

#!/bin/bash
# mk_live.sh [extra ref ...] - (re)makes the trial tree: factory-next + every wip/d* with code (+ extra refs, e.g. fp/kitm), every row live. Never pushed.
set -u
REPO=/home/user/sentient_npc_worldsim_xxx_medacurt; L=$REPO/.claude/worktrees/live; cd $REPO
if [ -e "$L" ]; then git -C "$L" reset -q --hard; git -C "$L" checkout -q --detach factory-next; git -C "$L" clean -fdq; else git worktree add -q --detach "$L" factory-next; fi
cd "$L" || exit 2
HERE=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/kitm/bin
A=$(printf 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01LFebKLjgRYFGwtw8PV6nH1')
for b in $(git for-each-ref refs/remotes/wip/ --format='%(refname:short)' | grep -E '^wip/d[1-6]-[a-z]+$') "$@"; do
  [ -z "$(git diff --stat factory-next...$b)" ] && { echo "no code: $b"; continue; }
  if git merge -q --no-ff -m "Trial: merge $b at $(git rev-parse --short $b)

$A" "$b" >/dev/null 2>/tmp/mk_live.err; then echo "merged $b $(git rev-parse --short $b)"; else echo "CONFLICT $b: $(git diff --name-only --diff-filter=U | tr '\n' ' ')"; git merge --abort; fi
done
grep -lE '^ *live *= *False|"live": *False|live=False' sentient/hollow/kspec/*.py | tee /dev/stderr | xargs -r sed -i -E 's/^( *live *= *)False/\1True/; s/("live": *)False/\1True/; s/live=False/live=True/'
bash "$HERE/trial_patches.sh" || true
git add -u && git commit -q -m "Trial: every row live

$A"
git log --oneline -1; git status --short | head

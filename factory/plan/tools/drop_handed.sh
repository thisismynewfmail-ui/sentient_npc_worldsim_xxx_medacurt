#!/bin/bash
# drop_handed.sh <id>... - removes this machine's worktrees of packages that another machine has now (their heads and edits were proven to be on GitHub first; see the check in runs/coord notes).
# A tree in which a program runs, or whose head is on no backup branch, or whose edits differ from the saved patch, stays and is named.
R=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; F=${F:-/tmp/claude-0/s/700943689241/scratchpad/factory}; cd "$R" || exit 1
busy=$(for p in /proc/[0-9]*/cwd; do readlink "$p" 2>/dev/null; done | sort -u)
for i in "$@"; do
  w=$R/.claude/worktrees/fp-$i; [ -d "$w" ] || continue
  grep -qF "$w" <<<"$busy" && { echo "$i: a program runs in it, left"; continue; }
  h=$(git -C "$w" rev-parse HEAD); on=""
  for r in $(git for-each-ref --contains "$h" --format='%(refname:strip=3)' refs/remotes/wip/ | grep -v '^wp28$'); do on=$r; break; done
  [ -n "$on" ] || { echo "$i: its commit ${h:0:8} is on no backup branch, left"; continue; }
  if [ -n "$(git -C "$w" status --porcelain -- . ':(exclude)*.pyc' | head -1)" ]; then
    ix=$F/tmp/ix.drop.$$; rm -f "$ix"; GIT_INDEX_FILE=$ix git -C "$w" read-tree HEAD; GIT_INDEX_FILE=$ix git -C "$w" add -A -- . ':(exclude)*.pyc' 2>/dev/null; GIT_INDEX_FILE=$ix git -C "$w" diff --cached --binary HEAD > "$ix.d"
    if git show "refs/remotes/wip/coord:factory/runs/$i/uncommitted.patch" 2>/dev/null | cmp -s - "$ix.d"; then :; else
      mkdir -p "$F/runs/$i"; cp "$ix.d" "$F/runs/$i/main_machine_last_edits.patch"; echo "$i: edits differ from the saved patch: kept as runs/$i/main_machine_last_edits.patch, tree left"; rm -f "$ix" "$ix.d"; continue; fi
    rm -f "$ix" "$ix.d"
  fi
  git worktree remove --force "$w" 2>/dev/null && echo "$i: removed (its commit is in wip/$on)" || echo "$i: git would not remove it"
done
git worktree prune

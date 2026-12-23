#!/bin/bash
# bootstrap.sh <package id>... - makes a fresh cloud machine able to work on factory packages exactly like the coordinator's machine:
#   the scratchpad's factory/ folder (briefs, design, handbook, reports, tools) from the branch wip/coord, the integration preview as the local
#   branch factory-next (+ its worktree), the other packages' branches as fp/<id> to read, and one branch fp/<id> + worktree for each package named here.
# Safe to run again: it never touches these packages' branches, trees or reports.   
# Env: REPO (the checkout), S (the scratchpad path every brief uses), SRC (remote name or url; default origin)
set -eu
REPO=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; SRC=${SRC:-origin}
W=claude/bold-tesla-5qkxg2-wip
cd "$REPO"
[ "$(git rev-parse --is-shallow-repository)" = false ] || git fetch -q --unshallow "$SRC"
mkdir -p "$S/factory"; grep -qxF '.claude/' .git/info/exclude 2>/dev/null || echo '.claude/' >> .git/info/exclude
[ $# -gt 0 ] && echo "$*" > "$S/factory/farm_packages.txt"
OWN=" $(cat "$S/factory/farm_packages.txt" "$S/factory/farm_extra.txt" 2>/dev/null || true) "
git fetch -q "$SRC" "+refs/heads/$W/*:refs/remotes/wip/*"
# 1. briefs, design, handbook, tools, the other packages' reports: always the newest - except the report folders of this machine's own packages (theirs are here)
T=$(mktemp -d); git archive refs/remotes/wip/coord factory | tar -x -C "$T"
for id in $OWN; do if [ -d "$S/factory/runs/$id" ]; then rm -rf "$T/factory/runs/$id"; fi; done
cp -r "$T/factory/." "$S/factory/"; rm -rf "$T"
# (this file is overwritten by the line above while bash still reads it: change it only BELOW this point, never above, so that a running copy goes on at the right byte)
# what the main coordinator holds about this machine's own packages (the first builder's notes, drafts, messages): always the newest, beside ours
for id in $OWN; do
  case "$id" in [0-9]|[0-9][0-9]) continue;; esac          # (farm_extra.txt begins with the machine's number)
  rm -rf "$S/factory/runs/$id/from_main"; mkdir -p "$S/factory/runs/$id/from_main"
  git archive refs/remotes/wip/coord "factory/runs/$id" 2>/dev/null | tar -x --strip-components=3 -C "$S/factory/runs/$id/from_main" 2>/dev/null || true
done
chmod +x "$S"/factory/plan/bin/* "$S"/factory/plan/*.sh "$S"/factory/plan/cloud/*.sh 2>/dev/null || true
# 2. the branches: factory and factory-next follow the coordinator's; other packages' branches as fp/<id>, to read (git show fp/wp23:<path>)
git update-ref refs/heads/factory refs/remotes/wip/factory
if [ -d .claude/worktrees/factory-next ]; then git -C .claude/worktrees/factory-next merge -q --ff-only refs/remotes/wip/factory-next
else git branch -q -f factory-next refs/remotes/wip/factory-next; git worktree add -q .claude/worktrees/factory-next factory-next; fi
for r in $(git for-each-ref --format='%(refname:strip=3)' refs/remotes/wip/); do
  case "$r" in coord|factory|factory-next|farm-*|*-notes) continue;; esac
  [ "$r" = wp28 ] && continue
  b=${r%-b[2-9]}                    # an amended branch is backed up as <id>-b2, -b3 ...: the highest one is the package's newest state (they sort after <id>).
  case "$OWN" in *" $b "*) continue;; esac                    # wip/wp28 itself is NOT ours: the owner's own unrelated work has that name; the package is wp28-b2
  git update-ref "refs/heads/fp/$b" "refs/remotes/wip/$r"
done
# packages without a branch of their own travel in the machines' carriers (carrier.sh: farm-<N>, factory/refs.txt): their heads as fp/<id>, their reports beside the others'
MINE="$OWN$(cat "$S/factory/farm_extra.txt" 2>/dev/null || true) "
for r in $(git for-each-ref --format='%(refname:strip=3)' refs/remotes/wip/); do
  case "$r" in farm-*) ;; *) continue;; esac
  git show "refs/remotes/wip/$r:factory/refs.txt" > "$S/factory/.refs.tmp" 2>/dev/null || continue
  while read -r i h; do
    case "$MINE" in *" $i "*) continue;; esac
    git update-ref "refs/heads/fp/$i" "$h" 2>/dev/null || true
    mkdir -p "$S/factory/runs/$i"; git archive "refs/remotes/wip/$r" "factory/runs/$i" 2>/dev/null | tar -x --strip-components=3 -C "$S/factory/runs/$i" 2>/dev/null || true
  done < "$S/factory/.refs.tmp"
done
# 3. this machine's packages
for id in $(cat "$S/factory/farm_packages.txt" 2>/dev/null); do                 # (the carrier's packages get theirs from recover.sh, at the carrier's commit)
  [ -d ".claude/worktrees/fp-$id" ] && continue
  case " $(cut -d' ' -f2- "$S/factory/farm_extra.txt" 2>/dev/null | tr '\n' ' ') " in *" $id "*) git show "refs/remotes/wip/farm-$(cut -d' ' -f1 "$S/factory/farm_extra.txt" | head -1):factory/refs.txt" 2>/dev/null | grep -q "^$id " && continue;; esac
  from=factory-next; for n in "" -b2 -b3 -b4 -b5 -b6 -b7 -b8 -b9; do [ "$id$n" = wp28 ] && continue; if git rev-parse -q --verify "refs/remotes/wip/$id$n" >/dev/null; then from=refs/remotes/wip/$id$n; fi; done      # (the newest of an amended branch; wip/wp28 itself is the owner's)
  git worktree add -q -B "fp/$id" ".claude/worktrees/fp-$id" "$from"; echo "$id: $(git log --oneline -1 "fp/$id" | cut -c1-70)"
done
[ "$(git config --get commit.gpgsign)" = true ] || echo "WARNING: commit signing is not on here"
echo "synced $(date -u +%H:%M:%S): factory-next $(git rev-parse --short factory-next), stubs $(git cat-file -e factory-next:sentient/hollow/dev_yoke.py 2>/dev/null && echo in || echo 'not yet')"

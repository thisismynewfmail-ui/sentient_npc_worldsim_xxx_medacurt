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
  # (a kind's row: its own words, the block's number from factory-next, put back below; elsewhere: what is there stays)
  case $b in wip/d*) X=theirs;; *) X=ours;; esac
  M=$(printf 'Trial: merge %s at %s\n\n%s' "$b" "$(git rev-parse --short $b)" "$A"); c=
  git merge -q --no-ff -m "$M" "$b" >/dev/null 2>&1 || { c=" (conflicts, $X: $(git diff --name-only --diff-filter=U | tr '\n' ' '))"; git merge --abort
    git merge -q --no-ff -X $X -m "$M" "$b" >/dev/null 2>&1 || { echo "CONFLICT $b: $(git diff --name-only --diff-filter=U | tr '\n' ' ')"; git merge --abort; continue; }; }
  echo "merged $b $(git rev-parse --short $b)$c"
done
python3 -B - <<'E'
import glob,re,subprocess
for f in glob.glob("sentient/hollow/kspec/*.py"):
    o=subprocess.run(["git","show","factory-next:"+f],capture_output=True,text=True).stdout; m=re.search(r'block=\{"id": (\d+)',o); s=open(f).read()
    if m and (n:=re.sub(r'(block=\{"id": )\d+',r'\g<1>'+m.group(1),s))!=s: open(f,"w").write(n); print("id",f,m.group(1))
E
grep -lE '^ *live *= *False|"live": *False|live=False' sentient/hollow/kspec/*.py | tee -a /tmp/mk_rows.txt | xargs -r sed -i -E 's/^( *live *= *)False/\1True/; s/("live": *)False/\1True/; s/live=False/live=True/'
bash "$HERE/trial_patches.sh" || true
git add -u && git commit -q -m "Trial: every row live

$A"
git log --oneline -1; git status --short | head

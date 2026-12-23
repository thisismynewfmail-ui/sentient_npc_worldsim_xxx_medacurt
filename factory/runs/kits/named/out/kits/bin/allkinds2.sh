#!/bin/bash
# allkinds2.sh <snap name> <base commit> [branch to merge first ...]: a scratch tree with every builder's kind (origin's wip/d1..d6
# refs) merged onto the base, in my own scratch clone - never pushed.  A named branch that conflicts: resolve30.py if it can, else said.
set -u
W=/home/user/sentient_npc_worldsim_xxx_medacurt
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits; R=$O/scratch-repo
G="git -C $R -c user.name=scratch -c user.email=scratch@invalid -c commit.gpgsign=false -c core.hooksPath=/dev/null"
name=$1; base=$(git -C $W rev-parse "$2"); shift 2
$G checkout -q -f --detach "$base" || exit 1
for b in "$@"; do
  sha=$(git -C $W rev-parse "$b")
  if $G merge --no-ff -q -m "scratch: $b" "$sha" > /tmp/claude-0/s/700943689241/scratchpad/factory/tmp/kits/merge.txt 2>&1; then echo "merged $b"
  else echo "CONFLICT $b: $($G diff --name-only --diff-filter=U | tr '\n' ' ')"; [ -n "${KEEP:-}" ] && exit 2; $G merge --abort 2>/dev/null || $G reset -q --hard; fi
done
n=0; bad=
while read -r ref sha; do
  [ "$($G rev-list --count "$sha" --not HEAD)" = 0 ] && continue
  if $G merge --no-ff -q -m "scratch: ${ref##*/}" "$sha" > /dev/null 2>&1; then n=$((n+1))
  else bad="$bad ${ref##*/}($($G diff --name-only --diff-filter=U | tr '\n' ' '))"; $G merge --abort 2>/dev/null || $G reset -q --hard; fi
done < <([ -n "${NOKINDS:-}" ] || git -C $W for-each-ref --format='%(refname) %(objectname)' refs/remotes/origin/claude/ | grep -E 'wip/d[1-6]-[a-z0-9]+ ')
echo "kinds merged $n; conflicts:${bad:- none}"
rm -rf "$O/snap/$name"; mkdir -p "$O/snap/$name"; $G archive HEAD | tar -x -C "$O/snap/$name"; $G rev-parse HEAD > "$O/snap/$name/.snap"; echo "$O/snap/$name $($G rev-parse --short HEAD)"

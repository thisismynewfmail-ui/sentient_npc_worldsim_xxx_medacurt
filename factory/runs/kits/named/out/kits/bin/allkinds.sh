#!/bin/bash
# allkinds.sh <snap name> [base commit in scratch-repo]: a scratch tree with every builder's kind live (wip/d* merged, never pushed)
set -u
W=/home/user/sentient_npc_worldsim_xxx_medacurt
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits; R=$O/scratch-repo
G="git -C $R -c user.name=scratch -c user.email=scratch@invalid -c commit.gpgsign=false -c core.hooksPath=/dev/null"
base=${2:-HEAD}
$G checkout -q -f --detach "$base" || exit 1
n=0; bad=
while read -r ref sha; do
  if $G merge --no-ff -q -m "scratch: $ref" "$sha" > /dev/null 2>&1; then n=$((n+1))
  else bad="$bad ${ref#wip/}($($G diff --name-only --diff-filter=U | tr '\n' ' '))"; $G merge --abort 2>/dev/null || $G reset -q --hard; fi
done < <(git -C $W for-each-ref --format='%(refname:short) %(objectname)' refs/remotes/wip | grep -E '^wip/d[1-6]-[a-z0-9]+ ')
echo "merged $n; conflicts:${bad:- none}"
rm -rf "$O/snap/$1"; mkdir -p "$O/snap/$1"; $G archive HEAD | tar -x -C "$O/snap/$1"; $G rev-parse --short HEAD > "$O/snap/$1/.snap"; echo "$O/snap/$1"

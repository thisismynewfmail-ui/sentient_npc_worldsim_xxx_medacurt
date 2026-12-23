#!/bin/bash
# carrier.sh <machine number> <package id>... - backs up packages for which this session has no branch of its own (kit*, ways*, d7-*) on the ONE branch it may always push:
#   claude/bold-tesla-5qkxg2-wip/farm-<N>. No other branch is touched, nothing is forced.
# One carrier commit: tree = factory/refs.txt ("<id> <sha>" a line) + factory/runs/<id>/ (reports and notes, no logs, no pictures); parents = the branch's last head, then every fp/<id>: so the code of
# each package travels with it. The coordinator reads refs.txt and takes each package at its sha. Run it after every commit worth keeping and every new report (farm_loop.sh runs it when farm_extra.txt exists:
# one package id a line). Nothing new = nothing pushed.
set -u
REPO=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; N=$1; shift; B=claude/bold-tesla-5qkxg2-wip/farm-$N
[ $# -gt 0 ] || set -- $(cut -d' ' -f2- "$S/factory/farm_extra.txt" 2>/dev/null); [ $# -gt 0 ] || { echo "no packages named"; exit 2; }
g() { git -C "$REPO" "$@"; }
[ -f "$S/factory/plan/tools/stage.py" ] && { python3 -B "$S/factory/plan/tools/stage.py" --write; bash "$S/factory/plan/tools/save_edits.sh" "$@" >/dev/null; }      # (the exact state travels along)
out=$(mktemp -d); par=; old=
g fetch -q origin "+refs/heads/$B:refs/remotes/wip/farm-$N" 2>/dev/null && old=$(g rev-parse "refs/remotes/wip/farm-$N") && par="-p $old"
mkdir -p "$out/factory"
for id in "$@"; do
  h=$(g rev-parse -q --verify "fp/$id") || { echo "$id: no branch fp/$id yet"; h=; }
  if [ -n "$h" ]; then
    bad=$(for c in $(g rev-list "$h" --not --remotes); do [ "$(g cat-file -p "$c" | grep -c '^gpgsig')" = 1 ] || echo "${c:0:9}"; done)
    [ -n "$bad" ] && { echo "$id: unsigned commits, its code is left out: $bad"; h=; }
  fi
  [ -n "$h" ] && { echo "$id $h" >> "$out/factory/refs.txt"; case " $par " in *" $h "*) ;; *) par="$par -p $h";; esac; }
  [ -d "$S/factory/runs/$id" ] || continue
  mkdir -p "$out/factory/runs/$id"
  (cd "$S/factory/runs/$id" && find . -type f -size -1024k \( -name '*.md' -o -name '*.json' -o -name '*.txt' -o -name '*.py' -o -name '*.mjs' -o -name '*.js' -o -name '*.patch' -o -name '*.diff' -o -name '*.sh' -o -path '*/named/*' -o -name 'FIXTURE_READY' \) ! -path './logs/*' -print0 | tar -c --null -T - | tar -x -C "$out/factory/runs/$id")
done
if grep -rIlE '[A-Za-z0-9._%+-]+@(gmail|outlook|hotmail|yahoo)\.' "$out" | head -1 | grep -q .; then echo "an e-mail address is in the notes: not pushed"; rm -rf "$out"; exit 3; fi
idx=$(mktemp -u); GIT_INDEX_FILE=$idx git --git-dir="$(g rev-parse --absolute-git-dir)" --work-tree="$out" add -A .; tree=$(GIT_INDEX_FILE=$idx g write-tree); rm -rf "$out" "$idx"
[ -n "$old" ] && [ "$tree" = "$(g rev-parse "$old^{tree}")" ] && { echo "nothing new"; exit 0; }
c=$(printf 'Carrier: %s\n\nfactory/refs.txt names each package and its commit (a parent of this one); factory/runs/ holds their reports.\n\nCo-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: %s\n' "$*" "$(cat "$S/factory/farm_session.txt" 2>/dev/null)" | g commit-tree -S "$tree" $par)
g push -q origin "$c:refs/heads/$B" && { g update-ref "refs/remotes/wip/farm-$N" "$c"; echo "farm-$N: carrier ${c:0:9} pushed ($*)"; }

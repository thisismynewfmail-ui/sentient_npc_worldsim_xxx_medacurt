#!/bin/bash
# push_pkg.sh [<package id>...] - backs packages up on GitHub: branch fp/<id> to wip/<id>, the report folder (no logs, no pictures) to wip/<id>-notes.
# Never forced: an amended branch goes to wip/<id>-b2, -b3 ... Default: this machine's packages (farm_packages.txt).
set -u
REPO=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; W=claude/bold-tesla-5qkxg2-wip; cd "$REPO"
if [ $# = 0 ]; then ex=" $(cat "$S/factory/farm_extra.txt" 2>/dev/null | tr '\n' ' ') "; set --; [ -s "$S/factory/farm_extra.txt" ] || echo "(no farm_extra.txt: every package here is taken for one with a branch of its own)"; for i in $(cat "$S/factory/farm_packages.txt"); do case "$ex" in *" $i "*) ;; *) set -- "$@" "$i";; esac; done; fi      # (what travels in the carrier has no branch of its own)
# every push carries the exact state: the stage each package is in, its agent's last steps, its unfinished edits (F/plan/cloud/pause.sh, recover.sh)
[ -f "$S/factory/plan/tools/stage.py" ] && { python3 -B "$S/factory/plan/tools/stage.py" --write; bash "$S/factory/plan/tools/save_edits.sh" "$@" >/dev/null; }
ATTRIB=$(printf 'Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>\nClaude-Session: %s' "$(cat "$S/factory/farm_session.txt" 2>/dev/null)")
for id in "$@"; do
  bad=$(for c in $(git rev-list "fp/$id" --not --remotes); do [ "$(git cat-file -p "$c" | grep -c '^gpgsig')" = 1 ] || echo "${c:0:9}"; done)
  if [ -n "$bad" ]; then echo "$id: unsigned commits, not pushed: $bad"
  elif [ "$(git rev-parse "fp/$id")" != "$(git rev-parse -q --verify "refs/remotes/wip/$id")" ]; then
    for n in "" -b2 -b3 -b4 -b5 -b6 -b7 -b8 -b9; do
      [ "$id$n" = wp28 ] && continue                    # (wip/wp28 is the owner's own unrelated branch: ours is wp28-b2, always)
      git push -q origin "fp/$id:refs/heads/$W/$id$n" 2>/dev/null && { echo "$id: branch pushed $(git rev-parse --short "fp/$id") $n"; [ -z "$n" ] && git update-ref "refs/remotes/wip/$id" "fp/$id"; break; }
    done
  fi
  [ -d "$S/factory/runs/$id" ] || continue
  out=$(mktemp -d); mkdir -p "$out/factory/runs/$id"
  (cd "$S/factory/runs/$id" && find . -type f -size -1024k \( -name '*.md' -o -name '*.json' -o -name '*.txt' -o -name '*.py' -o -name '*.mjs' -o -name '*.js' -o -name '*.patch' -o -name '*.diff' -o -name '*.sh' -o -path '*/named/*' \) ! -path './logs/*' -print0 | tar -c --null -T - | tar -x -C "$out/factory/runs/$id")
  if grep -rIlE '[A-Za-z0-9._%+-]+@(gmail|outlook|hotmail|yahoo)\.' "$out" | head -1 | grep -q .; then echo "$id: an e-mail address is in the notes: not pushed"; rm -rf "$out"; continue; fi
  idx=$(mktemp -u); GIT_INDEX_FILE=$idx git --git-dir="$REPO/.git" --work-tree="$out" add -A .; tree=$(GIT_INDEX_FILE=$idx git --git-dir="$REPO/.git" write-tree); rm -rf "$out" "$idx"
  par=; git fetch -q origin "+refs/heads/$W/$id-notes:refs/remotes/wip/$id-notes" 2>/dev/null && par="-p refs/remotes/wip/$id-notes"
  [ -n "$par" ] && [ "$tree" = "$(git rev-parse "refs/remotes/wip/$id-notes^{tree}")" ] && continue
  c=$(printf 'Notes and reports of %s\n\n%s\n' "$id" "$ATTRIB" | git commit-tree -S "$tree" $par)
  git push -q origin "$c:refs/heads/$W/$id-notes" && echo "$id: notes pushed ${c:0:7}"
done

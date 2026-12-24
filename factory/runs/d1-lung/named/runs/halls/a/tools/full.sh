#!/bin/bash
# full.sh <name> <commit>...: a web folder holding all the given commits merged one after another, as the director will merge them, without a worktree or a branch -> out/halls-a/web_<name>/web
#   (git merge-tree; hollow/index.js's one line `this.parts = [...]`, to which every new part of the hub adds its name, is joined by join_parts.py; any other conflict is printed and stops it)
#   last: with my MOOD_GLSL in, a hall's architecture (bmat.js, the BATCH form's matters) takes a little of the light for goods overhead: `mUp = 0.15;` - the director's one line
REPO=/home/user/sentient_npc_worldsim_xxx_medacurt; T=$(dirname "$(readlink -f "$0")"); O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a; N=$1; shift; cd $REPO
c=$(git rev-parse "$1"); shift; ix=$O/mix_index.$$; export GIT_INDEX_FILE=$ix
for x in "$@"; do
  x=$(git rev-parse "$x"); out=$(git merge-tree --write-tree --name-only "$c" "$x"); rc=$?; t=$(echo "$out" | head -1)
  if [ $rc != 0 ]; then
    files=$(echo "$out" | sed -n '2,/^$/p' | sed '/^$/d' | sort -u)
    [ "$files" = web/js/hollow/index.js ] || { echo "CONFLICT with $(git log -1 --format='%h %s' $x | cut -c1-80):"; echo "$files"; rm -f $ix; exit 1; }
    git show "$t:web/js/hollow/index.js" | python3 -B $T/join_parts.py > $ix.js || { rm -f $ix $ix.js; exit 1; }
    b=$(git hash-object -w "$ix.js"); git read-tree "$t"; git update-index --cacheinfo 100644,$b,web/js/hollow/index.js; t=$(git write-tree); echo "index.js joined for $(git log -1 --format=%h $x)"
  fi
  c=$(git -c commit.gpgsign=false commit-tree "$t" -p "$c" -p "$x" -m "a mix to look at, on no branch")
done
rm -f $ix $ix.js; rm -rf "$O/web_$N"; mkdir -p "$O/web_$N"; git archive "$c" web | tar x -C "$O/web_$N"
sed -i 's#  if (vA.z > 1.5) { LL = vec3(vA.xy / 255.0, 1.0); GI /= 255.0; GC \*= uGlowI; }#  if (vA.z > 1.5) { LL = vec3(vA.xy / 255.0, 1.0); GI /= 255.0; GC *= uGlowI; mUp = 0.15; }#' $O/web_$N/web/js/hollow/bmat.js
echo "$O/web_$N/web  mUp line: $(grep -c 'mUp = 0.15' $O/web_$N/web/js/hollow/bmat.js)"

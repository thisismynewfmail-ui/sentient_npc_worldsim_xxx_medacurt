#!/bin/bash
# merge_try.sh <out web folder> <commit>...: what a merge of these commits gives, tried away from the repository (its objects are only read; the new ones go to a scratch folder):
# names every file with a conflict and unpacks the merged web/ (conflicts keep both sides, as git writes them)
REPO=/home/user/sentient_npc_worldsim_xxx_medacurt; OUT=$1; shift
G=/tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-t/objs; mkdir -p $G
export GIT_OBJECT_DIRECTORY=$G GIT_ALTERNATE_OBJECT_DIRECTORIES=$REPO/.git/objects GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@localhost GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@localhost
C=$(git -C $REPO rev-parse "$1"); shift
for x in "$@"; do
  r=$(git -C $REPO merge-tree --write-tree --name-only --messages "$C" "$x"); rc=$?
  T=$(echo "$r" | head -1); echo "+ $x: rc $rc, tree ${T:0:9}"; [ $rc = 0 ] || echo "$r" | sed -n '2,$p' | grep -v '^$' | cut -c1-200
  C=$(git -C $REPO commit-tree "$T" -p "$C" -p "$(git -C $REPO rev-parse "$x")" -m try </dev/null)
done
rm -rf "$OUT"; mkdir -p "$OUT.t"; git -C $REPO archive "$C" web | tar -x -C "$OUT.t"; mv "$OUT.t/web" "$OUT"; rmdir "$OUT.t"; echo "web: $OUT  (commit ${C:0:9} in $G)"

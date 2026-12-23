#!/bin/bash
# scratch trees of what the next merges will make, from HEAD or (merged_trees.sh <scratch copy>) from HEAD with that copy's two files:
# tree_next (factory-next + mine), tree_clip (fp/clip + mine). The suite: the preview's side in every conflict; KIND.memory: clip_resolve.py
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2; C=HEAD
if [ -n "$1" ]; then
  export GIT_INDEX_FILE=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/tmp_index; rm -f $GIT_INDEX_FILE; git read-tree HEAD
  for f in web/js/hollow/devices.js tests/test_hollow_factory_client.py; do git update-index --cacheinfo 100644,$(git hash-object -w "$1/$f"),$f; done
  C=$(git commit-tree $(git write-tree) -p HEAD -m "scratch: a trial merge's side"); rm -f $GIT_INDEX_FILE; unset GIT_INDEX_FILE
fi
one() {   # one <branch> <dir>
  T=$(git merge-tree --write-tree --name-only $1 $C); X=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/$2; rm -rf $X; mkdir -p $X; git archive $(echo "$T" | head -1) | tar -x -C $X
  echo "== $1 ($(git log --oneline -1 $1 | cut -c1-70)): $(echo "$T" | sed -n '2,$p' | grep CONFLICT)"
  s=$X/tests/test_hollow_factory_client.py; grep -c "^<<<<<<<" $s
  python3 -B - $s <<'EOP'
import re,sys
p=sys.argv[1]; t=open(p,encoding='utf-8').read()
n=len(re.findall(r'^<<<<<<< ',t,flags=re.M))
t=re.sub(r'<<<<<<< [^\n]*\n(.*?)=======\n.*?>>>>>>> [^\n]*\n',lambda m:m.group(1),t,flags=re.S)
open(p,'w',encoding='utf-8').write(t); print('   the suite: %d conflicts, the preview\'s side taken'%n)
EOP
  d=$X/web/js/hollow/devices.js; if grep -q "^<<<<<<<" $d; then cp $d /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/clip_conflict.js; python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/fix2/clip_resolve.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/clip_conflict.js $d && echo "   KIND.memory: clip_resolve.py"; fi
  grep -rl "^<<<<<<<" $X/web/js $X/tests | head -3
}
one factory-next tree_next; one fp/clip tree_clip
echo "made from $(git log --oneline -1 $C | cat)"

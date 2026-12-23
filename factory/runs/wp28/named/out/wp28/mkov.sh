set -e
rm -rf /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov; mkdir -p /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/base; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp28
git archive HEAD sentient tests tools docs data 2>/dev/null | tar x -C /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/base || git archive HEAD sentient tests | tar x -C /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/base
find /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/base -name '*.pyc' -delete
for b in $(git for-each-ref --format='%(refname:short)' 'refs/heads/fp/d[1-6]-*'); do
  id=${b#fp/}; key=${id#*-}; [ -d /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/$id ] && continue
  git merge-base --is-ancestor $b factory-next && continue
  cp -rl /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/base /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/$id
  for f in sentient/hollow/dev_$key.py sentient/hollow/kspec/$key.py sentient/hollow/klines/$key.py tests/kinds/$key.py; do
    if git cat-file -e $b:$f 2>/dev/null; then rm -f /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/$id/$f; git show $b:$f > /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/$id/$f; fi
  done
  (cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/$id; git init -q .)
  echo "$id $key $(git rev-parse --short $b)"
done > /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp28/ov/list.txt

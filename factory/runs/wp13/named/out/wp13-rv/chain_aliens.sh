#!/bin/bash
# test_hollow_aliens three times on the trunk and on the base 76526d4 at the same hash seeds (one heavy at a time)
S=/tmp/claude-0/s/700943689241/scratchpad
OUT=$S/factory/out/wp13-rv/chain_aliens.out
HR=$S/factory/plan/bin/hrun
while pgrep -f "wp13-rv/chain_base.sh" >/dev/null; do sleep 5; done
waitlane() {
  while true; do
    flock -n $S/heavy01.lock true 2>/dev/null && return
    flock -n $S/heavy23.lock true 2>/dev/null && return
    sleep 3
  done
}
echo "start $(date -Is)" >> $OUT
for hs in 0 1 2; do
  for tree in rv-wp13 rv-wp13-base; do
    cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/$tree || continue
    waitlane
    echo "== $tree PYTHONHASHSEED=$hs" >> $OUT
    PYTHONHASHSEED=$hs $HR wp13-rv heavy 2400 tests/test_hollow_aliens.py >> $OUT 2>&1
  done
done
echo "done $(date -Is)" >> $OUT

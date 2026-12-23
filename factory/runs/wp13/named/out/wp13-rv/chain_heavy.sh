#!/bin/bash
# re-verify heavy chain (one heavy at a time, through hrun): before each run, wait until a lane is free so hrun's
# non-blocking tries take it (never two of mine at once)
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13 || exit 2
S=/tmp/claude-0/s/700943689241/scratchpad
HR=$S/factory/plan/bin/hrun
P=$S/factory/out/wp13-rv/probes
OUT=$S/factory/out/wp13-rv/chain_heavy.out
waitlane() {
  while true; do
    flock -n $S/heavy01.lock true 2>/dev/null && return
    flock -n $S/heavy23.lock true 2>/dev/null && return
    sleep 3
  done
}
echo "start $(date -Is)" >> $OUT
for job in "$P/pa_roundtrip.py" "$P/pb_junk_load.py" tests/test_hollow.py tests/test_hollow_safety.py tests/test_hollow_body_devices.py tests/test_hollow_work_devices.py tests/test_hollow_holds.py tests/test_hollow_aliens.py; do
  waitlane
  $HR wp13-rv heavy 2400 $job >> $OUT 2>&1
done
echo "done $(date -Is)" >> $OUT

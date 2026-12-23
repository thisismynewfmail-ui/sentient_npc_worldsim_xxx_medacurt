H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/next; $H wp15r3 heavy 600 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/probes/r3b_wired_run.py
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/nextp; $H wp15r3 heavy 600 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/probes/r3b_wired_run.py
$H wp15r3 light 100 tests/test_hollow_logistics.py
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp15r3; $H wp15r3 heavy 900 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/probes/r3b_mutate.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp15r3 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/mut /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/probes/r3b_fuzz.py
$H wp15r3 heavy 580 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/probes/r3b_race.py 600 300 split 9000
echo AFTER4 DONE

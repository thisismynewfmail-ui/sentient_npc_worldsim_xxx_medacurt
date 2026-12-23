H=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees
cd $W/orchard-scratch; $H/plan/bin/hrun d2-orchard heavy 1200 tests/test_hollow_kind.py --kind orchard --world 2>&1 | tail -1
cd $W/fp-d2-orchard
$H/plan/bin/hrun d2-orchard heavy 900 tests/test_hollow_people.py --no-browser 2>&1 | tail -1
for t in holds cantor2 background safety saves captive_mind body_devices work_devices; do $H/plan/bin/hrun d2-orchard heavy 900 tests/test_hollow_$t.py 2>&1 | tail -1; done
echo ALLDONE

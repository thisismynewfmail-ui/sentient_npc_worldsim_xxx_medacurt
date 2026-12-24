H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp15r3
git rev-parse HEAD
for t in logistics economy background; do $H wp15r3 timed 900 tests/test_hollow_$t.py; done
$H wp15r3 light 300 tests/test_hollow_econz.py
$H wp15r3 light 300 tests/test_hollow_words.py
for s in 1 77 4242; do PYTHONHASHSEED=$s $H wp15r3 light 120 tests/test_hollow_logistics.py; done
echo ACCEPT5A DONE
$H wp15r3 heavy 3000 tests/test_hollow.py
$H wp15r3 heavy 1800 tests/test_hollow_creative.py
echo ACCEPT5 DONE

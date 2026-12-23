H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
while pgrep -f "wp21a/heavy2.sh" >/dev/null; do sleep 3; done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp21a; echo TIP; for i in 1 2; do $H wp21a heavy 900 tests/test_hollow_holds.py; done
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp21a/base; echo BASE; for i in 1 2 3; do $H wp21a heavy 900 tests/test_hollow_holds.py; done
for t in registry cantor2 capsule_place; do $H wp21a timed 900 tests/test_hollow_$t.py; done

H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
while pgrep -f "wp21a/heavy" >/dev/null; do sleep 3; done
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp21a; for i in 1 2 3 4; do $H wp21a timed 900 tests/test_hollow_creative.py; done
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp21a/base; echo BASE; for i in 1 2 3; do $H wp21a timed 900 tests/test_hollow_creative.py; done

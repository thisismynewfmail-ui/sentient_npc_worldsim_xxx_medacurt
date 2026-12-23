until grep -q "ACCEPT4 DONE" /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/accept4.txt; do sleep 3; done
for r in 1 2 3; do for d in /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp15r3 /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/base; do cd $d; echo "== $r $d"; /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp15r3 timed 300 tests/test_hollow_background.py; done; done
cd /tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/base; /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun wp15r3 light 100 tests/test_hollow_words.py
echo AB4 DONE

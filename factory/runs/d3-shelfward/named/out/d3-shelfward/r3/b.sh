export PYTHONDONTWRITEBYTECODE=1
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward; r(){ /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d3-shelfward "$@" | cut -c1-200; }
case $1 in
1) r light 900 tests/test_hollow_kind.py --kind shelfward; for s in 1 2 3; do FUZZ_SEED=$s r light 900 tests/test_hollow_kind.py --kind shelfward; done; r light 600 tests/test_hollow_lines.py; r light 600 tests/test_hollow_words.py; r light 600 tests/test_hollow_minds2.py --kind shelfward; r light 600 tests/test_hollow_captive_mind.py --no-world;;
2) r timed 900 tests/test_hollow_cantor2.py --kind shelfward; r timed 900 tests/test_hollow_panel_kind.py --kind shelfward; r heavy 3000 tests/test_hollow_kind.py --kind shelfward --world;;
esac
echo DONE

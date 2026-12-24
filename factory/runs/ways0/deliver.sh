#!/bin/bash
# the delivery's suites on the worktree's current state: deliver.sh <tag>
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-ways0 || exit 2
HR=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways0/deliver_$1.txt
: > "$R"
echo "# $(git rev-parse --short HEAD) $(date -Is)" >> "$R"
run() { $HR ways0 "$@" 2>/dev/null | tail -1 >> "$R"; }
run light 900 tests/test_hollow_registry.py &
run light 900 tests/test_hollow_words.py &
run light 900 tests/test_hollow_seams.py &
wait
run light 900 tests/test_hollow_factory_client.py &
run light 900 tests/test_hollow_panel_math.py &
run light 1200 tests/test_hollow_kind.py --live &
wait
run light 900 tests/test_hollow_growth.py --unit &
run light 900 tests/test_hollow_standins.py &
run light 900 tests/test_hollow_kept.py &
wait
run timed 900 tests/test_hollow_decks.py
echo "# done $(date -Is)" >> "$R"

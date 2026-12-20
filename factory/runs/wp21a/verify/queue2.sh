#!/bin/bash
Q=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp21a/verify/q.sh
B=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp21a
BASE=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp21a-base
cd $BASE && $Q wp21a-v heavy 900 tests/test_hollow_capsule_place.py
cd $B && $Q wp21a-v heavy 2400 tests/test_hollow_panel.py --world
cd $B && $Q wp21a-v heavy 1500 tests/test_hollow.py
cd $B && $Q wp21a-v heavy 1200 tests/test_hollow_holds.py
cd $B && $Q wp21a-v heavy 1200 tests/test_hollow_captive_mind.py
cd $B && $Q wp21a-v heavy 1200 tests/test_hollow_plan_msg.py
cd $B && $Q wp21a-v heavy 1200 tests/test_hollow_aliens.py
cd $B && $Q wp21a-v heavy 1200 tests/test_hollow_town_watch.py
echo QUEUE2 DONE

#!/bin/bash
# every command of 03_economy.md's section 3 that runs on the preview, and the whole demo; HEAD of the preview first
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next
D=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit
export PYTHONDONTWRITEBYTECODE=1
cd $W; echo "HEAD $(git rev-parse --short HEAD)"
echo "== registry"; timeout 120 python3 -B tests/test_hollow_registry.py > $D/scratch/economy/registry_now.txt 2>&1; echo "rc $?"; grep "^FAIL" $D/scratch/economy/registry_now.txt | cut -c1-200; tail -1 $D/scratch/economy/registry_now.txt
echo "== E10"; timeout 60 python3 -B -c "import sys; sys.path.insert(0,'tests'); import test_hollow_economy as T; T.sec_e10(); sys.exit(bool(T.FAILS))" 2>&1 | tail -4 | cut -c1-220; echo "rc ${PIPESTATUS[0]}"
echo "== F2, A12"; timeout 120 python3 -B -c "import sys; sys.path.insert(0,'tests'); import test_hollow_cantor2 as T; T.f2_answers(); T.a12_live(); sys.exit(bool(getattr(T,'FAILS',[])))" 2>&1 | tail -5 | cut -c1-220; echo "rc ${PIPESTATUS[0]}"
echo "== the demo"; timeout 200 python3 -B $D/demo/economy/run_demo.py > $D/scratch/economy/demo_now.txt 2>&1; echo "rc $?"; grep "FAIL" $D/scratch/economy/demo_now.txt | cut -c1-220; tail -4 $D/scratch/economy/demo_now.txt
echo "== twin self-test"; timeout 200 python3 -B tests/hivetwin.py --self-test 2>&1 | tail -3 | cut -c1-260

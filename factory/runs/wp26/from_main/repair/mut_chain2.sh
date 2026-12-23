#!/bin/bash
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp26 || exit 2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair
D=$R/dbg
$H wp26 light 900 $R/mutate.py "$PWD" m11 web/js/hollow/chores.js $D/m11_old.txt $D/m11_new.txt tests/test_hollow_chores.py > $R/m11_out.txt 2>&1
$H wp26 light 900 $R/mutate.py "$PWD" m12 web/js/hollow/chores.js $D/m12_old.txt $D/m12_new.txt tests/test_hollow_chores.py > $R/m12_out.txt 2>&1
$H wp26 light 900 $R/mutate.py "$PWD" m13 web/js/hollow/chores.js $D/m13_old.txt $D/m13_new.txt tests/test_hollow_chores.py > $R/m13_out.txt 2>&1
$H wp26 light 900 $R/mutate.py "$PWD" m14 web/js/person.js $D/m14_old.txt $D/m14_new.txt tests/test_hollow_chores.py > $R/m14_out.txt 2>&1
echo MUT-DONE

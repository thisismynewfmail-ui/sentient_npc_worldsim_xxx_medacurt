R=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$R/out/wp14r3; H=$R/plan/bin/hrun; V=$R/runs/wp14r3/verify
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14r3
while [ $(grep -c "^wp14r3" $O/acc.txt) -lt 19 ]; do sleep 5; done
cd $W; for t in v_birth_probe v_birth_probe2 v_birth_probe3 v_birth_probe4; do $H wp14r3 heavy 1800 $V/$t.py; done
cd $O/next; PYTHONHASHSEED=1 $H wp14r3 heavy 1500 tests/test_hollow_town_watch.py; $H wp14r3 light 600 tests/test_hollow_words.py
echo DONE

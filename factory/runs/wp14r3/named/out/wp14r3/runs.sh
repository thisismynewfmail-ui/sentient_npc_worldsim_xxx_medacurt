R=/tmp/claude-0/s/700943689241/scratchpad/factory; O=$R/out/wp14r3; H=$R/plan/bin/hrun
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14r3
if [ $1 = mut ]; then
 for m in base mut/merge mut/birthax mut/waitsax mut/heldax mut/bothlocks mut/outpad mut/sync mut/record mut/padplace mut/home; do
  cd $O/$m; echo "== $m"; PYTHONHASHSEED=1 $H wp14r3 heavy 900 $O/births_only.py; L=$(ls -t $R/runs/wp14r3/logs/*births* | head -1); grep '^FAIL\|Trace' $L | cut -c1-330; done
else cd $W
 for h in 1 2 3 4 5 7 11 13 - -; do if [ $h = - ]; then unset PYTHONHASHSEED; else export PYTHONHASHSEED=$h; fi; echo "HS=$h"; $H wp14r3 heavy 1500 tests/test_hollow_town_watch.py; done
 unset PYTHONHASHSEED
 for t in test_hollow_plan_msg test_hollow test_npc_life test_npc_states test_hollow_route test_hollow_creative smoke_server test_display_stand; do $H wp14r3 heavy 1800 tests/$t.py; done
 $H wp14r3 light 600 tests/test_hollow_words.py
fi

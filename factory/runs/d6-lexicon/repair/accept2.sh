R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon; S=$R/repair/accept2.txt; : > $S
x() { l=$1; t=$2; shift 2; o=$(N=400 bash $R/r.sh $l $t "$@"); echo "== $*: $(echo "$o" | head -1 | cut -c1-90)" >> $S; echo "$o" | grep -a "^ *FAIL\|^ValueError" | head -8 | cut -c1-300 >> $S; }
x light 600 tests/test_hollow_kind.py --kind lexicon
x light 600 tests/test_hollow_captive_mind.py --no-world
x light 600 tests/test_hollow_minds2.py --kind lexicon
x light 600 tests/test_hollow_panel_kind.py --kind lexicon
x light 600 tests/test_hollow_factory_client.py
x light 600 tests/test_hollow_devices.py
x light 600 tests/test_hollow_standins.py
x light 900 tests/test_hollow_chores.py
x browser 900 tests/test_hollow_shaders.py --kinds lexicon
x browser 900 node tools/hollow_devices_gallery.mjs --kinds lexicon --sheets device --port 8894 --out $O/r2
cd $O/base; echo "== BASE decks" >> $S; PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_decks.py 2>&1 | grep -a "^ *FAIL" | cut -c1-250 >> $S
cd $O/st; echo "== safety diff" >> $S; PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_safety.py 2>&1 | grep -a "^DIFF" >> $S
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon; echo "== take_gate" >> $S; PYTHONDONTWRITEBYTECODE=1 python3 -B $R/repair/take_gate.py 2>&1 | tail -4 | cut -c1-200 >> $S
echo "== run.py" >> $S; PYTHONDONTWRITEBYTECODE=1 python3 -B $R/../devkit/demo/client/run.py --kind lexicon --tree $PWD | grep -a "near:\|FAIL\|failures\|all" | cut -c1-200 >> $S
echo "== mind" >> $S; PYTHONDONTWRITEBYTECODE=1 python3 -B $R/../devkit/demo/mind/check_mind.py --kind lexicon 2>&1 | tail -2 >> $S
echo DONE >> $S

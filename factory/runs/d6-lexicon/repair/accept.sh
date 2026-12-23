R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon; S=$R/repair/accept4.txt; : > $S
x() { l=$1; t=$2; shift 2; o=$(N=400 bash $R/r.sh $l $t "$@"); echo "== $*: $(echo "$o" | head -1 | cut -c1-90)" >> $S; echo "$o" | grep -a "^ *FAIL\|Traceback\|Error:" | head -8 | cut -c1-300 >> $S; }
x light 600 tests/test_hollow_kind.py --kind lexicon
x light 900 tests/test_hollow_panel_kind.py --kind lexicon
x light 900 tests/test_hollow_kind.py --kind lexicon --world
x light 600 tests/test_hollow_lines.py
x light 600 tests/test_hollow_words.py
x light 600 tests/test_hollow_captive_mind.py --no-world
x light 600 tests/test_hollow_minds2.py --kind lexicon
x light 900 tests/test_hollow_registry.py
x light 900 tests/test_hollow_panel.py
x light 900 tests/test_hollow_factory_client.py
x light 900 tests/test_hollow_people.py --no-browser
x light 900 tests/test_hollow_devices.py
x light 900 tests/test_hollow_standins.py
x light 900 tests/test_hollow_panel_client.py
x browser 900 tests/test_hollow_shaders.py --kinds lexicon
x heavy 1500 tests/test_hollow_chores.py
x heavy 1500 tests/test_hollow_safety.py
x heavy 1500 tests/test_hollow_controls_fuzz.py --kind lexicon
x timed 1500 tests/test_hollow_economy.py
x timed 1500 tests/test_hollow_cantor2.py
x heavy 1500 tests/test_hollow_growth.py
x light 900 tests/test_hollow_kept.py
x light 900 tests/test_hollow_seams.py
x light 900 tests/test_hollow_nopreg.py
x light 900 tests/test_hollow_people.py --kind lexicon --no-browser
x heavy 1200 tests/test_hollow_logistics.py
x heavy 1200 tests/test_hollow_framework2.py
x heavy 1200 tests/test_hollow_saves.py
x heavy 1200 tests/test_hollow_creative.py
x heavy 1200 tests/test_hollow_decks.py
x browser 900 node tools/hollow_devices_gallery.mjs --kinds lexicon --sheets all --port 8894 --out /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon/r4
echo DONE >> $S

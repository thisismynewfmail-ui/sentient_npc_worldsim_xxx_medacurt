H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd $1
$H d2-yoke-v light 900 tests/test_hollow_kind.py --kind yoke > $2.kind 2>&1; echo kind $? >> $2.sum
for s in registry words lines; do $H d2-yoke-v light 900 tests/test_hollow_$s.py > $2.$s 2>&1; echo $s $? >> $2.sum; done
$H d2-yoke-v light 900 tests/test_hollow_panel.py --kind yoke > $2.panel 2>&1; echo panel $? >> $2.sum
FUZZ_SEED=90817 $H d2-yoke-v light 1500 tests/test_hollow_controls_fuzz.py --kinds yoke > $2.fuzz 2>&1; echo fuzz $? >> $2.sum
$H d2-yoke-v light 900 tests/test_hollow_minds2.py --kind yoke > $2.minds2 2>&1; echo minds2 $? >> $2.sum
$H d2-yoke-v light 900 tests/test_hollow_captive_mind.py --no-world > $2.cmind 2>&1; echo cmind $? >> $2.sum
$H d2-yoke-v light 1500 tests/test_hollow_cantor2.py --kind yoke > $2.cantor2 2>&1; echo cantor2 $? >> $2.sum
for s in economy chores ground devices background; do [ -f tests/test_hollow_$s.py ] && { $H d2-yoke-v light 1500 tests/test_hollow_$s.py > $2.$s 2>&1; echo $s $? >> $2.sum; }; done
echo done >> $2.sum

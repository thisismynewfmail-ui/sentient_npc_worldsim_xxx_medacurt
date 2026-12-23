H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun; cd $1; O=$2
r(){ n=$1; shift; $H d2-yoke-rv2 light 1500 "$@" > $O/s_$n.txt 2>&1; echo $n $? >> $O/suites.sum; }
r kind tests/test_hollow_kind.py --kind yoke
r panel_kind tests/test_hollow_panel_kind.py --kind yoke
r panel tests/test_hollow_panel.py --kind yoke
for s in lines words registry devices shaders economy chores ground safety standins; do r $s tests/test_hollow_$s.py; done
r fuzz tests/test_hollow_controls_fuzz.py --kind yoke
r minds2 tests/test_hollow_minds2.py --kind yoke
r cmind tests/test_hollow_captive_mind.py --no-world
r cantor2 tests/test_hollow_cantor2.py --kind yoke
r fclient tests/test_hollow_factory_client.py --kind yoke
r people tests/test_hollow_people.py --kind yoke --no-browser
echo DONE >> $O/suites.sum

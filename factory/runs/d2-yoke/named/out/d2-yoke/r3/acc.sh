F=/tmp/claude-0/s/700943689241/scratchpad/factory; H=$F/plan/bin/hrun; export PYTHONDONTWRITEBYTECODE=1
r(){ l=$1; shift; $H d2-yoke $l 1500 "$@" 2>&1 | tail -1 | sed "s|^|[$*] |"; }
r light tests/test_hollow_kind.py --kind yoke
r light tests/test_hollow_kind.py --live
r timed tests/test_hollow_panel_kind.py --kind yoke
r light tests/test_hollow_minds2.py --kind yoke
r light tests/test_hollow_controls_fuzz.py --kind yoke
r light tests/test_hollow_captive_mind.py --no-world
for s in lines words devices shaders standins registry chores economy safety nopreg kept panel factory_client seams background; do r light tests/test_hollow_$s.py; done
r light tests/test_hollow_cantor2.py --kind yoke
r light $F/runs/devkit/demo/mind/check_mind.py --kind yoke
r heavy tests/test_hollow_kind.py --kind yoke --world
r heavy tests/test_hollow_ground.py
r browser tests/test_hollow_people.py --kind yoke
echo ACCEPTANCE DONE

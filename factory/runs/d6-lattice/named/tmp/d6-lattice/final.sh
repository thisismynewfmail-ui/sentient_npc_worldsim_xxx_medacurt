F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $1; export PYTHONDONTWRITEBYTECODE=1; L=$F/runs/d6-lattice/logs
r(){ lane=$1; shift; o=$($F/plan/bin/hrun d6-lattice $lane 900 "$@" | tail -1); log=${o##*log=}; echo "$* :: $(echo $o | cut -d' ' -f3-5)"; grep "^FAIL" "$log" | cut -c1-260; }
if [ "$2" = mine ]; then
r light tests/test_hollow_kind.py --kind lattice; r light tests/test_hollow_kind.py --kind lattice --live; r browser tests/test_hollow_panel_kind.py --kind lattice
r light tests/test_hollow_minds2.py --kind lattice; r heavy tests/test_hollow_controls_fuzz.py --kind lattice; r light tests/test_hollow_factory_client.py --kind lattice; r light tests/test_hollow_people.py --kind lattice; fi
for s in registry lines captive_mind framework2 minds2 chores safety factory_client panel panel_client economy econz cantor2 standins shaders words devices ground nopreg people; do r light tests/test_hollow_$s.py; done
[ "$2" = mine ] && r heavy tests/test_hollow_kind.py --kind lattice --world; r light tests/test_hollow_seams.py; r light tests/test_hollow_growth.py; r light tests/test_hollow_holds.py
echo DONE

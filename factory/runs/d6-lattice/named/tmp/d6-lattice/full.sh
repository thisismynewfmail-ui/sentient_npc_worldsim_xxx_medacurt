F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd $1; export PYTHONDONTWRITEBYTECODE=1
r(){ lane=$1; shift; o=$($F/plan/bin/hrun d6-lattice $lane 1500 "$@" | tail -1); log=${o##*log=}; echo "$* :: $(echo $o | cut -d' ' -f3-5)"; grep "^FAIL" "$log" | cut -c1-300; }
if [ "$2" = mine ]; then
r light tests/test_hollow_kind.py --kind lattice; r browser tests/test_hollow_panel_kind.py --kind lattice; r light tests/test_hollow_minds2.py --kind lattice
r light tests/test_hollow_factory_client.py --kind lattice; r light tests/test_hollow_people.py --kind lattice; r light $F/runs/d6-lattice/proofs/icare.py
r light tests/test_hollow_floor2.py --kind lattice; r light tests/test_hollow_castes2.py --kind lattice --unit; r browser tests/test_hollow_shaders.py --kinds lattice
r heavy tests/test_hollow_kind.py --kind lattice --world; fi
for s in registry captive_mind framework2 minds2 safety factory_client panel panel_client economy econz cantor2 standins devices ground nopreg seams growth holds; do r light tests/test_hollow_$s.py; done
echo DONE

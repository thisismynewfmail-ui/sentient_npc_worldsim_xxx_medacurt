. /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-arbour/sync.sh
H="$F/plan/bin/hrun d2-arbour"
g(){ d=$1; l=$2; n=$3; shift 3; cd $d; $H $l 900 tests/$n.py "$@"; lg=$(ls -t $F/runs/d2-arbour/logs/*_$n.log|head -1); grep -E "^ *FAIL|Traceback" $lg | cut -c1-330; }
g $SB light test_hollow_kind --kind arbour
g $SB light test_hollow_castes2 --kind arbour --unit
for t in lines words panel_math panel_client shaders standins; do g $WT_ light test_hollow_$t; done
g $WT_ light test_hollow_panel --kind arbour
g $WT_ light test_hollow_registry
g $WT_ heavy test_hollow_devices
g $WT_ heavy test_hollow_people --kind arbour
g $WT_ heavy test_hollow_factory_client --kind arbour
g $WT_ heavy test_hollow_economy
g $WT_ heavy test_hollow_minds2 --kind arbour
g $WT_ heavy test_hollow_captive_mind --no-world
g $WT_ heavy test_hollow_safety
g $WT_ heavy test_hollow_controls_fuzz --kinds arbour
g $WT_ timed test_hollow_cantor2
echo GATES DONE

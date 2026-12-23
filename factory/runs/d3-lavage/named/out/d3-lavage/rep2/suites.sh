cd "$1"; H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
run(){ $H d3-lavage "$@" | tail -1; }
for t in "words" "lines" "holds" "standins" "captive_mind --no-world" "devices" "econz" "panel_client" "panel" "saves" "registry" "minds2" "minds2 --kind lavage" "factory_client" "chores" "framework2" "safety" "logistics" "creative" "seams" "nopreg" "controls_fuzz --kinds lavage" "people --no-browser" "panel_kind --kind lavage"; do set -- $t; n=$1; shift; run light 1500 tests/test_hollow_$n.py "$@"; done
for n in economy cantor2 background; do run timed 1500 tests/test_hollow_$n.py; done
run browser 1200 tests/test_hollow_shaders.py

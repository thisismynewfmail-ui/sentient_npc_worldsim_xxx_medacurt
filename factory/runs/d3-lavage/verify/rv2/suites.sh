F=/tmp/claude-0/s/700943689241/scratchpad/factory; H="$F/plan/bin/hrun d3-lavage-rv2"
cd $1; tag=$2
for s in 1 2; do $H light 500 tests/test_hollow_kind.py --kind lavage; done
for t in "kind.py --kind lavage --world" "registry.py" "chores.py" "minds2.py" "minds2.py --kind lavage" "words.py" "lines.py" "holds.py" "panel.py" "panel_kind.py --kind lavage" "panel_client.py" "economy.py" "background.py" "creative.py" "safety.py" "logistics.py" "controls_fuzz.py --kinds lavage" "econz.py" "standins.py" "devices.py" "captive_mind.py --no-world" "framework2.py" "saves.py" "cantor2.py --kind lavage" "castes2.py --kind lavage" "floor2.py --kind lavage" "factory_client.py" "factory_client.py --kind lavage" "people.py --no-browser"; do
 set -- $t; [ -f tests/test_hollow_$1 ] || { echo "ABSENT $t"; continue; }
 echo ">>> $tag $t"; $H light 900 tests/test_hollow_$t 2>&1 | tail -3; done

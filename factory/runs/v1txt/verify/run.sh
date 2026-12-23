#!/bin/bash
F=/tmp/claude-0/s/700943689241/scratchpad/factory; H=$F/plan/bin/hrun; O=$F/runs/v1txt/verify/results.txt; : > $O
r(){ l=$1; t=$2; shift 2; $H v1txt-v $l $t "$@" > $F/runs/v1txt/verify/logs/$(basename $1 .py).txt 2>&1; echo "rc $? $*" >> $O; }
(for t in words lines devices panel_client standins; do r light 900 tests/test_hollow_$t.py; done; r light 900 tests/test_hollow_kind.py --kind cocoon; r light 600 tests/test_hud.py --no-browser; echo LIGHT done >> $O) &
(r heavy 1500 tests/test_hollow_captive_mind.py; r heavy 1500 tests/test_hollow_body_devices.py; r timed 900 tests/test_hollow_registry.py; r timed 900 tests/test_hollow_factory_client.py; echo HEAVY done >> $O) &
(r browser 1200 tests/test_hollow_people.py; r browser 900 tests/test_hollow_shaders.py; echo BROWSER done >> $O) &
wait; echo ALL >> $O

#!/bin/bash
# acceptance (light): $1 = tree
cd $1; H="/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d2-yoke"
run(){ $H $1 400 "${@:2}" >/dev/null; L=$(ls -t /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-yoke/logs/*.log|head -1); echo "== ${*:2} :: $(tail -1 $L)"; grep "^ *FAIL\|Error\|usage:\|unrecog" $L | cut -c1-420 | head -8; }
[ -f tests/test_hollow_kind.py ] && run light tests/test_hollow_kind.py --kind yoke
run light tests/test_hollow_registry.py
run light tests/test_hollow_panel.py --kind yoke
run light tests/test_hollow_controls_fuzz.py --kinds yoke
run light tests/test_hollow_minds2.py
run light tests/test_hollow_lines.py
run light tests/test_hollow_words.py
run light tests/test_hollow_captive_mind.py --no-world
run light tests/test_hollow_cantor2.py --kind yoke
run light tests/test_hollow_standins.py
run light tests/test_hollow_factory_client.py

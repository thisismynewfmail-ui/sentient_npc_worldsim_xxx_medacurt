#!/bin/bash
# the trunk with the pending chunk hand-off applied (scratch copy r2/ho): what turns red the day it lands, and the wheel's seats
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2
H=/tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun
cd $P/ho
$H wp13-rv light 900 $P/attack/wheel_client.py
$H wp13-rv light 600 tests/test_hollow_framework2.py
$H wp13-rv light 600 tests/test_hollow_devices.py
$H wp13-rv light 600 tests/test_hollow_safety.py --unit
$H wp13-rv light 600 tests/test_hollow_standins.py
$H wp13-rv light 600 tests/test_hollow_factory_client.py
$H wp13-rv light 600 tests/test_hollow_panel.py --unit
$H wp13-rv light 600 tests/test_hollow_words.py
echo done

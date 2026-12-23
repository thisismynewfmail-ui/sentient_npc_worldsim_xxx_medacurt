F=/tmp/claude-0/s/700943689241/scratchpad/factory; cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-drover
run(){ lane=$1; shift; $F/plan/bin/hrun d3-drover $lane 600 "$@" | tail -1 | sed 's/log=.*//'; grep -E "^FAIL" $(ls -t $F/runs/d3-drover/logs/*.log | head -1) | cut -c1-260; }
run light tests/test_hollow_registry.py; run light tests/test_hollow_panel.py --kind drover; run light tests/test_hollow_lines.py; run light tests/test_hollow_words.py; run light tests/test_hollow_devices.py
run light tests/test_hollow_captive_mind.py --no-world; run light tests/test_hollow_minds2.py --no-world; run light tests/test_hollow_cantor2.py --kind drover; run heavy tests/test_hollow_controls_fuzz.py --kinds drover
run light tests/test_hollow_factory_client.py --kind drover; run light tests/test_hollow_people.py --kind drover; run light tests/test_hollow_standins.py; run browser tests/test_hollow_shaders.py --kinds drover
for sd in 1 2 12345; do FUZZ_SEED=$sd run light tests/test_hollow_kind.py --kind drover; done; ls tests/test_hollow_castes2.py tests/test_hollow_floor2.py

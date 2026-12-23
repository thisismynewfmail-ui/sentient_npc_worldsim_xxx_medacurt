F=/tmp/claude-0/s/700943689241/scratchpad/factory; S=$F/out/d3-drover/gate; cp -r $F/runs/d3-drover/draft/. $S/; sed -i 's/live=False/live=True/' $S/sentient/hollow/kspec/drover.py; cd $S; export PYTHONDONTWRITEBYTECODE=1
for sd in "$@"; do FUZZ_SEED=$sd timeout 60 python3 -B tests/test_hollow_kind.py --kind drover 2>&1 | grep -E "^FAIL|^drover:" | cut -c1-230; done

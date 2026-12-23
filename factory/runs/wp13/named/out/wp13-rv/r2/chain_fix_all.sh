#!/bin/bash
# the proposals, in ONE heavy lane: the mutations against the proposed tests; ten seeds; the record fuzz on the repair
P=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp13-rv/r2; cd $P/fixtry; export PYTHONDONTWRITEBYTECODE=1
echo "@@ MUTATIONS"; python3 -B $P/attack/mut_rv3.py 2>&1 | cut -c1-280
echo "@@ SEEDS"; $P/chain_fixt.sh
echo "@@ FUZZ"; python3 -B $P/attack/fz_fix.py $P/attack/fz_fix.json 2>&1 | tail -3
echo "@@ ALL END"

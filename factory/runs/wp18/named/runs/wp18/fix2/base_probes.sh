#!/bin/bash
# the re-verifier's confirming probes against MY untouched worktree (baseline)
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp18-r2; R=$F/runs/wp18/rv; O=$F/out/wp18-rv/fix2; I=$F/out/wp18-rv
export PYTHONDONTWRITEBYTECODE=1
cd $W
python3 -B $R/p_seats_data.py $W $O/seats_data.json > $O/seats_data.out 2>&1; tail -5 $O/seats_data.out
python3 - <<PY
import json; d=json.load(open("$O/seats_data.json")); print("rows", len(d["rows"]), d["count"])
PY
python3 -B $R/rvh.py $W $R/p_seats.mjs all --data $O/seats_data.json > $O/seats_base.out 2>&1; head -c 3000 $O/seats_base.out; echo
python3 -B $R/rvh.py $W $R/p_broken.mjs all > $O/broken_base.out 2>&1; tail -c 1500 $O/broken_base.out; echo
python3 -B $R/rvh.py $W $R/p_pick.mjs all > $O/pick_base.out 2>&1; tail -c 1500 $O/pick_base.out; echo

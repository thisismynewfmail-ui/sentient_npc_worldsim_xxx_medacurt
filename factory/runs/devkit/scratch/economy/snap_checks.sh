#!/bin/bash
# needs a snapshot first: mkdir -p tree && git -C <repo> archive <commit> sentient tests tools | tar -x -C tree && echo <commit> > tree/WHAT
# the demo, the proof on places and U-E of the drafts over the private snapshot scratch/economy/tree (a committed tip of the preview + the newest runner)
S=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/scratch/economy
export PYTHONDONTWRITEBYTECODE=1 HOLLOW_TREE=$S/tree
cd $S/tree; echo "TREE $(cat WHAT)"
echo "== demo"; timeout 120 python3 -B $S/../../demo/economy/run_demo.py > $S/now/demo_snap.txt 2>&1; echo "rc $?"; grep "FAIL" $S/now/demo_snap.txt | cut -c1-240; tail -3 $S/now/demo_snap.txt
echo "== v_places"; timeout 60 python3 -B $S/v_places.py 2>&1 | tail -16 | cut -c1-200
[ -n "$DRAFTS" ] || exit 0          # (DRAFTS=1: U-E of the drafts named, too)
for k in "$@"; do
  timeout 60 python3 -B $S/v_ue_kinds.py $k > $S/ue/$k.snap.txt 2>&1
  echo "$k: $(grep '^== ' $S/ue/$k.snap.txt | tail -1 | cut -c1-100)"; grep "FAIL" $S/ue/$k.snap.txt | grep "U-E" | cut -c1-230
  grep -q "^== " $S/ue/$k.snap.txt || tail -2 $S/ue/$k.snap.txt | cut -c1-200
done

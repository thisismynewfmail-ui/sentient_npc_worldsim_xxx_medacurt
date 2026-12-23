#!/bin/bash
# final1.sh: in one place of the queue - the first plan's identity, the sketches of all sixteen, the five changed variants' facts and sheets
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/z6
export PYTHONDONTWRITEBYTECODE=1
rc=0
echo "== identity"; $O/scratch/identity.sh || rc=1
echo "== sketches"; python3 -B $O/scratch/sketch.py $O/snap/i $O/sheets/sketch_final.txt all medium || rc=1
echo "== facts"; python3 -B $O/scratch/quickfacts.py $O/snap/i 4,5,6,8,11 medium,large harvest,labor || rc=1
echo "== sheets"; mkdir -p $O/sheets/t3; python3 -B $O/scratch/plans.py $O/snap/i $O/sheets/t3 4,5,6,8,11 medium,large || rc=1
echo "batch rc=$rc"; exit $rc

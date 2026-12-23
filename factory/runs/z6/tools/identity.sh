#!/bin/bash
# identity.sh: the plans of factory-next's own generator (dd46038) against the branch's first plan, 30 plans, every byte
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/z6
export PYTHONDONTWRITEBYTECODE=1
python3 -B $O/scratch/planhash.py $O/base_next $O/scratch/hash_next.json || exit 1
python3 -B $O/scratch/planhash.py $O/snap/i $O/scratch/hash_i.json || exit 1
echo "against factory-next dd46038:"; python3 -B $O/scratch/cmphash.py $O/scratch/hash_next.json $O/scratch/hash_i.json || exit 1
echo "against the generator this package began from:"; python3 -B $O/scratch/cmphash.py $O/scratch/hash_base.json $O/scratch/hash_i.json || exit 1

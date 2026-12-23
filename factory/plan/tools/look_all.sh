#!/bin/bash
# look_all.sh - dumps the trial tree's large hive, its people and every kind's places, then photographs every machine in its real place (look_live.sh), two at a time
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/look; T=$F/runs/halls/a/tools; L=$F/out/coord/live
( cd $W && $F/plan/bin/hrun coord light 900 python3 -B $T/dump_hive.py $W $L/large --size large --seed 4242 --doctrine harvest > $L/dump_large.log 2>&1
  $F/plan/bin/hrun coord light 900 python3 -B $T/dump_people.py $W $L/people.json > $L/dump_people.log 2>&1
  python3 -B $F/plan/tools/dump_spots.py $W $L/spots_large.json large 4242 harvest > $L/dump_spots.log 2>&1 )
cat $L/dump_spots.log | tail -1
K=(inmost lung galvanic stepmill galley throatway yoke somnarium palate orchard arbour vigil carousel tally shelfward carillon lavage drover orrery spinneret thorn bellows bloom censer consoler murmur ganglion ignition lattice mimic lexicon mindseye mirrorhands)
[ $# -gt 0 ] && K=("$@")
a=(); b=(); i=0; for k in "${K[@]}"; do [ $((i%2)) = 0 ] && a+=($k) || b+=($k); i=$((i+1)); done
bash $F/plan/tools/look_live.sh "${a[@]}" > $L/look1.log 2>&1 & bash $F/plan/tools/look_live.sh "${b[@]}" > $L/look2.log 2>&1 & wait
echo "pictures: $(cat $L/look1.log $L/look2.log | grep -c ' ok ') of ${#K[@]}"; cat $L/look1.log $L/look2.log | grep -v ' ok '

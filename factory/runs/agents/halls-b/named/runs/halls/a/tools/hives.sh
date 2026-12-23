#!/bin/bash
# hives.sh: the three hives of ways1's fixtures on the worktree's code, with the rails in their plan message
export PYTHONDONTWRITEBYTECODE=1
for q in "medium harvest 1234 hvm" "small labor 4242 hvs" "large choir 77 hvl"; do set -- $q
  python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/tools/dump_hive.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h1 /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a/$4 --size $1 --doctrine $2 --seed $3 && python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/tools/with_ways.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a/$4/data.json /tmp/claude-0/s/700943689241/scratchpad/factory/runs/ways1/fixture_$1.json
done
python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/a/tools/dump_people.py /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h1 /tmp/claude-0/s/700943689241/scratchpad/factory/out/halls-a/people90.json

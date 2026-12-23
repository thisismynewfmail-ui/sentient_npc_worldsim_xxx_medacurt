#!/bin/bash
# look.sh <name> [size]: the client gate, then one device sheet
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lattice; cd $W
PYTHONDONTWRITEBYTECODE=1 python3 -B $F/runs/devkit/demo/client/run.py --kind lattice --tree $W | grep "^FAIL\|near:\|static\|FAILED\|ALL"
$F/plan/bin/hrun d6-lattice browser 900 node tools/hollow_devices_gallery.mjs --kinds lattice --sheets ${3:-device} --size ${2:-384x288} --port 8867 --out $F/out/d6-lattice/$1 | tail -1
sed -n '/browser errors\|gates failed/,$p' $(ls -t $F/runs/d6-lattice/logs/*node.log | head -1) | cut -c1-300

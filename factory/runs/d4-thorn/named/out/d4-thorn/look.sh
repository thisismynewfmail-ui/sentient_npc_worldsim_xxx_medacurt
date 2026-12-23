#!/bin/bash
# look.sh <n> [sheets] [size]: fit, quick client gate, a sheet
F=/tmp/claude-0/s/700943689241/scratchpad/factory; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn; cd $W; export PYTHONDONTWRITEBYTECODE=1
[ -z "$NOQ" ] && (python3 -B $F/out/d4-thorn/q.py | grep -v "^ok" | cut -c1-400 &
python3 -B $F/runs/devkit/demo/look/check_fit.py web/js/hollow/kind_thorn.js web/js/hollow/pose_thorn.js --repo $W 2>&1 | cut -c1-420; wait)
r=$($F/plan/bin/hrun d4-thorn browser 900 node tools/hollow_devices_gallery.mjs --kinds thorn --sheets ${2:-device} --size ${3:-480x360} --port 8841 --out $F/out/d4-thorn/g$1 2>&1 | tail -1); sed -n '/gates failed/,$p' ${r##*log=}

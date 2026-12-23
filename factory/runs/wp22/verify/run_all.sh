#!/bin/bash
# Run every WP-22 verifier probe from the worktree root given as $1 (default: the verifier's worktree); output to stdout.
W=${1:-/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-wp22}
D=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp22/verify
cd "$W" || exit 2
for p in probe1 probe2 probe3 probe4 probe5 probe7 probe8 probe9 probe10 probe11 probe12 probe13 probe6; do
  echo "=== $p"
  PYTHONDONTWRITEBYTECODE=1 timeout 300 nice -n 10 python3 -B "$D/$p.py" 2>&1 | grep -E "^(ok|BAD|     )" | cut -c1-400
done

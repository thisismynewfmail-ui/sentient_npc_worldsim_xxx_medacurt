#!/bin/bash
# backup_loop.sh [N=900] [IDLE=4] - run backup_wip.sh every N seconds. Ends by itself once the build goes quiet:
# after IDLE passes in a row with no branch moved (factory, factory-gen, fp/*), it exits (0). A container restart
# stops it too; the coordinator starts it again after recover.sh, and again while workflows are still committing.
D=$(cd "$(dirname "$0")" && pwd); N=${1:-900}; IDLE=${2:-4}
R=${FACTORY_REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}
LOG=${BACKUP_LOG:-/tmp/claude-0/s/700943689241/scratchpad/factory/runs/backup.log}
refs() { git -C "$R" for-each-ref --format='%(refname) %(objectname)' refs/heads/factory refs/heads/factory-gen refs/heads/fp/ | sha1sum; }
last=""; quiet=0
while true; do
  now=$(refs)
  if [ "$now" = "$last" ]; then quiet=$((quiet+1)); else quiet=0; fi
  if [ "$quiet" -ge "$IDLE" ]; then echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) loop: no branch moved in $IDLE passes; stopping" >> "$LOG"; exit 0; fi
  "$D/backup_wip.sh" || "$D/backup_wip.sh"        # one retry at once on a network error; the next pass in N s anyway
  last=$now
  timeout "$N" tail -f /dev/null
done

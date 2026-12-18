#!/bin/bash
# backup_loop.sh - run backup_wip.sh every N seconds (default 900) until stopped (a container restart stops it too;
# the coordinator starts it again after recover.sh).
D=$(cd "$(dirname "$0")" && pwd); N=${1:-900}
while true; do
  "$D/backup_wip.sh" || "$D/backup_wip.sh"        # one retry at once on a network error; the next pass in N s anyway
  timeout "$N" tail -f /dev/null
done

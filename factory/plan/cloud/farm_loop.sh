#!/bin/bash
# farm_loop.sh - for a background command on a helper machine: every 4 minutes the coordinator's newest preview, handbook and branches (bootstrap.sh again),
# every third pass a push of this machine's packages (and, when F/farm_extra.txt says "<machine number> <id> <id> ...", carrier.sh for the ones without a branch of their own). Ends by itself after 110 minutes: start it again while packages are in work.
D=$(cd "$(dirname "$0")" && pwd); S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; n=0; end=$(( $(date +%s) + 6600 ))
while [ "$(date +%s)" -lt "$end" ]; do
  bash "$D/bootstrap.sh" 2>&1 | tail -1; n=$((n+1)); [ $((n % 3)) = 0 ] && { bash "$D/push_pkg.sh" 2>&1; [ -s "$S/factory/farm_extra.txt" ] && bash "$D/carrier.sh" $(cat "$S/factory/farm_extra.txt") 2>&1; }
  timeout 240 tail -f /dev/null
done
echo "farm loop over: start it again if packages are still in work"

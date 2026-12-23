#!/bin/bash
# run one heavy suite through hrun once a lane is free (polls both lanes; never blocks behind a browser run)
S=/tmp/claude-0/s/700943689241/scratchpad
H=$S/factory/plan/bin/hrun
while true; do
  if flock -n $S/heavy01.lock true 2>/dev/null || flock -n $S/heavy23.lock true 2>/dev/null; then break; fi
  sleep 10
done
exec $H "$@"

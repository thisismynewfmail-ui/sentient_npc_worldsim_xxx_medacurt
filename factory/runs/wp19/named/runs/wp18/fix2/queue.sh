#!/bin/bash
# my waiting runs share their slots: whichever of them gets a lane works off the jobs not yet taken (jobs/NN_name.sh, one after
# another), until its own time is nearly used up: queue.sh <seconds it may still start new ones in> [only jobs that match]
export PYTHONDONTWRITEBYTECODE=1
J=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp18/fix2/jobs; O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp18-rv/fix2/jobs; t0=$(date +%s); did=0
while :; do
  got=
  for j in $(ls $J/*.sh 2>/dev/null | sort | grep -E "${2:-.}"); do
    n=$(basename $j .sh); mkdir $O/$n.taken 2>/dev/null || continue
    got=$n; break
  done
  [ -z "$got" ] && break
  s=$(date +%s); echo "## $got start $(date -Is) (in $(basename "${1:-?}"))"
  bash $J/$got.sh > $O/$got.log 2>&1; rc=$?
  echo "## $got rc=$rc $(( $(date +%s) - s ))s"; echo "rc=$rc $(( $(date +%s) - s ))s" > $O/$got.done; did=$((did+1))
  [ $(( $(date +%s) - t0 )) -gt "$1" ] && break
done
echo "## $did jobs"

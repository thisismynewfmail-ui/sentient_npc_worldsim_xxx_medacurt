#!/bin/bash
# perstate.sh: each staged state's own sections, on HEAD's tree with that state laid on it
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/kits
rc=0
for p in "10_standing:standing usable unseen" "20_hooks:standing hooks spent" "30_undone:undone stray hooks" "40_trays:trays undone" "50_hoard:hoard trays" "60_called:called hoard" ; do
  st=${p%%:*}; secs=${p#*:}
  $O/bin/stsnap.sh ps_$st $st > /dev/null
  ( cd $O/snap/ps_$st && echo "######## $st: $secs" && PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_ground.py $secs | grep -v "^ok" ; exit ${PIPESTATUS[0]} ) || { echo "######## RED $st"; rc=1; }
done
exit $rc

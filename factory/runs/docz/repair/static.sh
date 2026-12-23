#!/bin/bash
# The repair's acceptance in one light slot (run from the worktree's root): the words suite, the ledger suite, the static
# page checks, the page against the measured code with its mutations.  Each into its own log; a piece whose log already
# ends in a result is not run again.
export PYTHONDONTWRITEBYTECODE=1
R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/docz/repair
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/docz/accept
L=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/docz/logs
echo "HEAD $(git rev-parse --short HEAD); files changed in the tree: $(git status --short | wc -l)"
bad=0
piece() {   # piece <name> <cmd...>
  local n=$1; shift
  if grep -q '^# rc=' "$O/$n.log" 2>/dev/null; then echo "$n: done before: $(tail -1 "$O/$n.log")"; return; fi
  local own=""
  case $n in words) own=111411_14436_test_hollow_words.log;; econz) own=111756_17039_test_hollow_econz.log;; page) own=112102_5127_page_check.log;; esac
  if [ -n "$own" ] && grep -q '^# start' "$L/$own" 2>/dev/null; then echo "$n: has its own slot ($own): not run here"; return; fi
  local t0=$SECONDS
  { echo "# $* (HEAD $(git rev-parse --short HEAD))"; "$@" 2>&1; echo "# rc=$? $((SECONDS - t0))s"; } > "$O/$n.log"
  local r; r=$(tail -1 "$O/$n.log"); echo "$n: $r"
  case "$r" in "# rc=0 "*) ;; *) bad=1;; esac
}
piece words python3 -B tests/test_hollow_words.py
piece econz python3 -B tests/test_hollow_econz.py
piece static bash $R/static_only.sh
piece econz_cpu bash -c 'time python3 -B tests/test_hollow_econz.py'
piece page python3 -B $R/page_check.py /tmp/claude-0/s/700943689241/scratchpad/factory/out/docz/hollow_31b4939.md docs/hollow.md --mutate
exit $bad

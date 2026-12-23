#!/bin/bash
S=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp31s; export PYTHONDONTWRITEBYTECODE=1
for t in a b; do
  ( cd $S/snap/$t && python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp31s/some_sections.py test_hollow_background sec_eq sec_reload > $S/bg_$t.log 2>&1
    echo "== background sec_eq sec_reload on $t: rc=$?"; grep "^FAIL\|Traceback\|^-- .* in " $S/bg_$t.log | cut -c1-400 )
done

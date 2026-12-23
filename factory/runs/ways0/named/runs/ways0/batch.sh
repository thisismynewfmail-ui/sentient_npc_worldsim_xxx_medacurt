#!/bin/bash
# batch.sh <name> <job>... : several of ways0's short suites one after the other in one lane (a job: "suite+arg+arg", or "tool:path+arg");
# out/ways0/logs/<job>.log, last line rc=<n>
O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways0/logs; mkdir -p $O; shift
export PYTHONDONTWRITEBYTECODE=1
for j in "$@"; do
  f=${j%%+*}; a=(); case "$j" in *+*) IFS='+' read -r -a a <<<"${j#*+}";; esac
  l=$O/$(echo "$j" | tr '/:+ ' '____').log; t0=$(date +%s)
  case "$f" in tool:*) f=${f#tool:};; *) f=tests/$f.py;; esac
  case "$f" in *.mjs) node "$f" "${a[@]}" > "$l" 2>&1;; *) python3 -B "$f" "${a[@]}" > "$l" 2>&1;; esac
  rc=$?; echo "rc=$rc  $(( $(date +%s) - t0 )) s" >> "$l"; echo "$(date +%T) $j rc=$rc $(( $(date +%s) - t0 )) s, FAIL lines: $(grep -c '^FAIL\|^ *FAIL' "$l")"
done

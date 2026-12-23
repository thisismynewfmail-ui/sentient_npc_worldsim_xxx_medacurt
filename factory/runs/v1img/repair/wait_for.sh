#!/bin/bash
# wait_for.sh <seconds> <log glob pattern> [grep pattern] - until the newest matching log has the pattern (default its rc line)
end=$((SECONDS + $1)); pat=${3:-"^# rc="}
while [ $SECONDS -lt $end ]; do f=$(ls -t /tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/logs/$2 2>/dev/null | head -1); [ -n "$f" ] && grep -q "$pat" "$f" && break; sleep 4; done
date -u +%H:%M:%S; tail -${4:-40} "$f" | cut -c1-${5:-300}

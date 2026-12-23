#!/bin/bash
# gate_state.sh - what the coordinator's suites on candidate commits have said so far (out/coord/next/<sha>/<suite>.log) as F/runs/gate_state.md: pictures and logs stay on this machine, this goes to GitHub.
S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; F=$S/factory; R=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; [ -d "$F/out/coord/next" ] || exit 0
{ echo "# The gates run on candidate commits (newest first; written on every backup pass)"
for d in $(ls -td "$F"/out/coord/next/*/ | head -8); do s=$(basename "$d"); echo; echo "## $s $(git -C "$R" log -1 --format='%ci %s' "$s" 2>/dev/null | cut -c1-120)"
  for f in "$d"*.log; do t=$(tail -n 1 "$f" | cut -c1-20); case "$t" in rc=*) echo "$t $(basename "$f" .log)";; *) echo "not-finished $(basename "$f" .log)";; esac; done | sort | awk '{a[$1]=a[$1]" "$2;n[$1]++} END{for(k in a) print "- "k" ("n[k]"):"a[k]}'
done; } > "$F/runs/gate_state.md.new" && { cmp -s "$F/runs/gate_state.md.new" "$F/runs/gate_state.md" && rm -f "$F/runs/gate_state.md.new" || mv "$F/runs/gate_state.md.new" "$F/runs/gate_state.md"; }

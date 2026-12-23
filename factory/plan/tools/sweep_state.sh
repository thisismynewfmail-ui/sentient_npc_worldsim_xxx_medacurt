#!/bin/bash
# sweep_state.sh <sha>... : one line a state of each sweep (out/coord/next/<sha>)
F=/tmp/claude-0/s/700943689241/scratchpad/factory
for d in "$@"; do for f in $F/out/coord/next/$d/*.log; do t=$(tail -n 1 $f | cut -c1-60); case "$t" in rc=*) echo "$t $(basename $f .log)";; *) echo "running $(basename $f .log)";; esac; done | sort | awk -v d=$d '{a[$1]=a[$1]" "$2;n[$1]++} END{for(k in a) if(k!="rc=0") print d,k,n[k]":"a[k]; else print d,k,n[k]}'; done

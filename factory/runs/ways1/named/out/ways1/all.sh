O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/ways1; export PYTHONDONTWRITEBYTECODE=1
for s in small medium large; do for d in ${D:-harvest labor}; do python3 -B $O/vp.py $s:$d all > $O/vlog/p_${s}_$d.txt 2>&1 & done; done; wait
grep -hv "faults" $O/vlog/p_* | awk '{print $4, $1, $5,$6}' | sort | uniq -c | sort -k2; grep -h Error $O/vlog/p_*; grep -hc "faults 0" $O/vlog/p_*|tr '\n' ' '

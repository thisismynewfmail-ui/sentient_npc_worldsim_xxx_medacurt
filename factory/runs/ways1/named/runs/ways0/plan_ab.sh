#!/bin/bash
# plan_ab.sh <base tree> <my tree> <out dir>: both trees' plan digests side by side (each in its own process)
export PYTHONDONTWRITEBYTECODE=1; mkdir -p "$3"
(cd "$1" && python3 -B "$(dirname "$0")/plan_ab.py" "$1" > "$3/plans_base.txt" 2> "$3/plans_base.err") & 
(cd "$2" && python3 -B "$(dirname "$0")/plan_ab.py" "$2" > "$3/plans_mine.txt" 2> "$3/plans_mine.err") & wait
tail -1 "$3/plans_base.err"; tail -1 "$3/plans_mine.err"
echo "lines: $(wc -l < "$3/plans_base.txt") base, $(wc -l < "$3/plans_mine.txt") mine; distinct digests $(awk '{print $6}' "$3/plans_mine.txt" | sort -u | wc -l)"
if [ -s "$3/plans_base.txt" ] && cmp -s "$3/plans_base.txt" "$3/plans_mine.txt"; then echo "ok   every plan is byte for byte the same in both trees"; else echo "FAIL plans differ"; diff "$3/plans_base.txt" "$3/plans_mine.txt" | head -20; exit 1; fi

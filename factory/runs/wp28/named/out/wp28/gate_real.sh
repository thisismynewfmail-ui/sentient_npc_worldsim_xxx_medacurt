T=$1; R=$2; shift 2; : > "$R"
while read id key sha; do
  cd "$T/$id" || continue; t0=$(date +%s)
  PYTHONDONTWRITEBYTECODE=1 timeout -k 10 900 python3 -B tests/test_hollow_floor2.py --kind $key "$@" > "$T/$id.log" 2>&1; rc=$?
  echo "== $id $key $sha rc=$rc $(( $(date +%s) - t0 ))s :: $(tail -1 $T/$id.log)" >> "$R"
  grep -E "^ *FAIL|Traceback|Error" "$T/$id.log" | cut -c1-400 | head -14 >> "$R"
done < "$T/list.txt"; echo DONE >> "$R"

for a in "10 d2.ring" "12 d2.ring" "13 d2.ring" "15 d2.ring" "4 d3.ring" "11 d3.ring" "5 d2.ring"; do echo "python3 -B tr2.py $a > tr2_$(echo $a|tr ' ' _).txt 2>&1"; done | xargs -P4 -I{} sh -c "{}"

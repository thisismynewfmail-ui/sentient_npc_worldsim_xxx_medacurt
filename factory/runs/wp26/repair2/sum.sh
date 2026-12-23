for k in 0 1 2 3; do sed "s/^G('boundary'/nth=$k;G('boundary'/" $1 >$2; python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair2/dbg.py $PWD $2 2>&1| grep '^==' ; done

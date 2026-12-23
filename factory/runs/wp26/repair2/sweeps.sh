cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp26; R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair2
for s in ${1:-5 6 7}; do (SEED=$s N=${2:-5000} python3 -B $R/dbg.py $PWD $R/sweep.js > $R/sw$s.txt) & done; wait
for s in ${1:-5 6 7}; do cat $R/sw$s.txt; done | grep "^[0-9]\.[0-9]* " | sort -rn > $R/sw.txt; wc -l < $R/sw.txt; head -${3:-14} $R/sw.txt | cut -c1-120

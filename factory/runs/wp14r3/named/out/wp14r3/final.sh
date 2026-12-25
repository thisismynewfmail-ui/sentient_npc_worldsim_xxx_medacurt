O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp14r3
bash $O/runs.sh acc > $O/acc.txt 2>&1; echo ACC-DONE >> $O/acc.txt
bash $O/runs.sh mut > $O/mut.txt 2>&1; echo MUT-DONE >> $O/mut.txt

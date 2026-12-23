O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp14r3
while kill -0 2149 2>/dev/null; do sleep 3; done
bash $O/runs.sh acc > $O/acc.txt 2>&1
echo ACC-DONE >> $O/acc.txt
R=/tmp/claude-0/s/700943689241/scratchpad/factory
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp14r3
for t in v_birth_probe v_birth_probe2 v_birth_probe3 v_birth_probe4; do $R/plan/bin/hrun wp14r3 heavy 1800 $R/runs/wp14r3/verify/$t.py; done > $O/after.txt 2>&1
echo DONE >> $O/after.txt

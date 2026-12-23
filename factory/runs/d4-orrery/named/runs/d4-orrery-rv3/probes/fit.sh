cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv3-d4-orrery; export PYTHONDONTWRITEBYTECODE=1
mk(){ mkdir -p /tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/fit/$1; python3 -B - $1 "$2" "$3" <<'P'
import re,sys
n,a,b=sys.argv[1:]; s=open("/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv3-d4-orrery/web/js/hollow/kind_orrery.js").read()
i=s.index("  demo: {"); j=s.index("\n",i)
s=s[:i]+"  demo: { st: { sp: 0.9, bowl: 0.85, %s, fl: 2, ln: 2, clue: { catches: [1, 0, 2] } }, st2: { sp: 0.9, bowl: 0.1, %s, fl: 1, ln: 1, clue: { catches: [1, 0, 2] } }, occ: 1 },"%(a,b)+s[j:]
open("/tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/fit/%s/kind_orrery.js"%n,"w").write(s)
P
RGOUT=/tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/fit/$1/rings.json /tmp/claude-0/s/700943689241/scratchpad/factory/plan/bin/hrun d4-orrery-rv3 light 1500 /tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/look/check_fit.py /tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/fit/$1/kind_orrery.js --repo /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv3-d4-orrery --heights 1.5,1.58,1.67,1.8,1.92 --modes endure,struggle:1,panic:1,despair:0:1,sag:0:1,talk > /tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/fit/$1/out.txt 2>&1; echo "fit $1 exit $?" >> /tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/logs/summary.txt; }
mk A "tilt: 0, cw: 0" "tilt: 1, cw: 1" &
mk B "tilt: 0, cw: 1" "tilt: 0.4, cw: 0" &
mk C "tilt: 1, cw: 0" "tilt: 0.7, cw: 1" &
wait
echo FITDONE >> /tmp/claude-0/s/584272172897/scratchpad/rv3-orrery/logs/summary.txt

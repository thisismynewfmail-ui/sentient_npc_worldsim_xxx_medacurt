cd /tmp/claude-0/s/584272172897/scratchpad/d4-orrery/r2/mut
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-orrery
m(){ python3 -B - "$1" "$2" "$3" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,(a,s.count(a)); open(p,'w').write(s.replace(a,b))
P
echo "=== $4"; PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kind.py --kind orrery 2>&1 | grep "FAIL" | cut -c1-230 | head -5; cp $W/$1 $1; }
echo "=== none"; PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kind.py --kind orrery 2>&1 | grep "FAIL\|failed" | cut -c1-230
m sentient/hollow/dev_orrery.py 's["hr_s"] > 0.0 else' 's["wait"] else' "latch on the draw"
m sentient/hollow/dev_orrery.py 'clamp(r / PM.ORRERY_ML)) if' '1.0) if' "rings ignore her fight"
m sentient/hollow/dev_orrery.py 'return self.rate(hive, dev, s["tense"]) if s["flow"]' 'return self.rate(hive, dev) if s["flow"]' "gauge ignores her fight"
m web/js/hollow/kind_orrery.js '  out: [RACK[0], RACK[1] + 0.14, RACK[2]], in:' '  in:' "no out"

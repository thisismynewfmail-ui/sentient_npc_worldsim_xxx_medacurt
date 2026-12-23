# guards mutated in the scratch base worktree (growth.py + test from the branch); each must turn the unit suite red
cd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-wp16-base || exit 1
git checkout -q --detach fp/wp16
F=sentient/hollow/growth.py
m(){ python3 -B - "$2" "$3" <<'P'
import sys
f="sentient/hollow/growth.py"; s=open(f).read(); a,b=sys.argv[1:]
assert s.count(a)>=1,"no match: "+a
open(f,"w").write(s.replace(a,b,1))
P
PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_growth.py --unit > /tmp/m.log 2>&1; echo "$1 rc=$? fails=$(grep -c ^FAIL /tmp/m.log)"; git checkout -q -- $F; }
m displays 'disp = getattr(H.s, "displays", None)' 'disp = getattr(H.s, "display", None)'
m capqueue 'sum(1 for e in q if isinstance(e, dict) and e.get("kind") == kind))
' '0)
'
m latepay 'paid = now if e.pop("short", False) else' 'paid = ctx["t0"] if e.pop("short", False) else'
m evqueue 'evs = [d for d in _ev_list(g) if d in allv]' 'evs = []'
m alarm '    _walk_out(H, hive, now, dec)
    hive["alarm"] = 0.0' '    _walk_out(H, hive, now, dec)'
m silentearly 'if _women(H, hive):
        _fail' 'if False:
        _fail'
m orders '    _no_orders(hive)
    _let_go_all(H, hive, now, recheck=True)' '    _let_go_all(H, hive, now, recheck=True)'
git status --short | head -3

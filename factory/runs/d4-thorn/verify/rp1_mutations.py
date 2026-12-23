"""Mutations of the repair round's guards in a copy of the tree: the Thorn's own checks must turn red for each."""
import subprocess, sys
R = '/tmp/claude-0/s/520430061618/scratchpad/d4-thorn-private/mt/'; D = R + 'sentient/hollow/dev_thorn.py'; S = open(D).read()
M = [
 ("the last charge asks for another", '(v["gl"] or gate["ch"])', 'gate["ch"]'),
 ("a second press takes the raw k", 'v["k0"] = left_of(med.get("dose") or {}, now)', 'v["k0"] = f_((med.get("dose") or {}).get("k"), 1.0)'),
 ("a press leaves kt standing", '            d.pop("kt", None)', '            pass'),
 ("a skip rewrites the gate's clock, peak or not", 'if ts and ("sk" not in d or at_peak(d, now)):', 'if ts and "sk" not in d:'),
 ("the player's air never runs out", 'def _spend(v, d):', 'def _spend(v, d):\n    return\n\n\ndef _spend0(v, d):'),
 ("eased, the climb goes on", '            v["lag"] = v["py"] = 0.0', '            pass'),
 ("a drop stopped on its way is lost", 'pr["ch"], pr["s"] = self.charges(dev), [dict(NOBODY)]', 'pr["s"] = [dict(NOBODY)]'),
 ("the boughs come though latched", '"bough": run and not pr.get("lt")', '"bough": run'),
]
bad = 0
try:
    for name, a, b in M[int(sys.argv[1]) if len(sys.argv) > 1 else 0:]:
        assert S.count(a) == 1, (name, S.count(a))
        open(D, 'w').write(S.replace(a, b))
        o = subprocess.run([sys.executable, '-B', 'tests/test_hollow_kind.py', '--kind', 'thorn', '--only', 'OWN'], cwd=R, capture_output=True, text=True).stdout
        F = [l.strip()[:170] for l in o.splitlines() if l.strip().startswith('FAIL')]
        print('red  ' if F else 'GREEN', name, '|', len(F), F[:1]); bad += not F
finally:
    open(D, 'w').write(S)
sys.exit(bad)

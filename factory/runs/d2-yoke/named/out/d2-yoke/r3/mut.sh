O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke/r3; cd $O/mt; D=sentient/hollow/dev_yoke.py; export PYTHONDONTWRITEBYTECODE=1
m(){ git checkout -q -- $D; python3 -B - "$2" "$3" <<'P' || { echo "--- $1: NOT APPLIED"; return; }
import sys; p='sentient/hollow/dev_yoke.py'; s=open(p).read(); assert s.count(sys.argv[1])==1,(s.count(sys.argv[1]),sys.argv[1]); open(p,'w').write(s.replace(sys.argv[1],sys.argv[2]))
P
python3 -B tests/test_hollow_kind.py --kind yoke > $O/m.txt 2>&1; echo "--- $1: rc $?"; grep FAIL $O/m.txt | cut -c1-200 | head -4; }
m unmutated 'e = clamp(f_(pr.get("em"), f_(pr.get("e"))))' 'e = clamp(f_(pr.get("em"), f_(pr.get("e"))))'
m 'water by last stroke' 'clamp(f_(pr.get("em"), f_(pr.get("e"))))' 'clamp(f_(pr.get("e")))'
m 'water ignores bias' '(0.7 + 0.3 * tone) * (0.5 + 0.5 * self._bias(dev))
' '(0.7 + 0.3 * tone)
'
m 'water ignores tone' '* (0.7 + 0.3 * tone) * (0.5 + 0.5 * self._bias(dev))
' '* (0.5 + 0.5 * self._bias(dev))
'
m 'water ignores bond' 'return e * (0.7 + 0.3 * clamp(f_(pr.get("bond"))))' 'return e * 0.7'
m 'bias in wear' 'ENERGY_H * self._bias(dev) * e) * GH' 'ENERGY_H * e) * GH'
m 'strain ignores bias' 'return self._bias(dev) * (1.0 + CARRY_X' 'return (1.0 + CARRY_X'
m 'near energy ignores bias' 'p["en"] - ENERGY_H * self._bias(dev) * h' 'p["en"] - ENERGY_H * h'
m 'far w ignores bias (332)' 'p["w"] += self._bias(dev) * h' 'p["w"] += h'
m 'far w ignores bias (346)' 'p["w"] += self._bias(dev) * self._worked' 'p["w"] += self._worked'
m 'panel energy ignores bias' '"energy": ENERGY_H * self._bias(dev) * h' '"energy": ENERGY_H * h'
m 'panel water ignores bias' '* (0.5 + 0.5 * self._bias(dev)) * f_(dev.get("mx")' '* f_(dev.get("mx")'
m 'drink offered' 'else None if c.v["awake"] else NO_DRINK' 'else None'
m 'drink guard' 'if n.body.unconscious: ' 'if False: '
m 'out never set' 'return bool(b.unconscious or b.collapsed)' 'return False'
m 'far end ignored' 'p["end"] = self._end(tk) if tk.get("dev") in (None, dev.get("id")) else None' 'p["end"] = None'
git checkout -q -- $D

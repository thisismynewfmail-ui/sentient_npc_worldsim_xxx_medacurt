O=/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3; T=$O/mt; rm -rf $T; cp -r $O/clone $T; cd $T; D=sentient/hollow/dev_yoke.py; export PYTHONDONTWRITEBYTECODE=1
m(){ cp $O/clone/$D $D; python3 -B - "$2" "$3" <<'P'
import sys; p='sentient/hollow/dev_yoke.py'; s=open(p).read(); assert s.count(sys.argv[1])>=1,sys.argv[1]; open(p,'w').write(s.replace(sys.argv[1],sys.argv[2]))
P
echo "--- $1"; python3 -B tests/test_hollow_kind.py --kind yoke > $O/m.txt 2>&1; echo "rc $?"; grep FAIL $O/m.txt | cut -c1-220 | head -6; }
m 'unmutated' 'ENERGY_H * self._bias(dev) * e) * GH' 'ENERGY_H * self._bias(dev) * e) * GH'
m 'bias in wear' 'ENERGY_H * self._bias(dev) * e) * GH' 'ENERGY_H * e) * GH'
m 'drink offered' 'else None if c.v["awake"] else NO_DRINK' 'else None'
m 'drink guard behind the offer' 'if n.body.unconscious: ' 'if False: '
m 'out never set' 'return bool(b.unconscious or b.collapsed)' 'return False'
m 'far end ignored' 'p["end"] = self._end(tk) if tk.get("dev") in (None, dev.get("id")) else None' 'p["end"] = None'

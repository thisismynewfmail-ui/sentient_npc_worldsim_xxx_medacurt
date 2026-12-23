O=$1; cd $2; f=sentient/hollow/dev_inmost.py
m(){ python3 - "$f" "$2" "$3" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)>=1,a; open(p,'w').write(s.replace(a,b,1))
P
PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_kind.py --kind inmost > $O/mut_$1.log 2>&1; echo "== $1 rc=$?"; grep -E "^ *FAIL" $O/mut_$1.log | cut -c1-200|head -4; git checkout -q -- $f; }
m ease 'return self._listen(H, hive, dev, n, ah, dtc, now, hold, "failing")' 'return []'
m eco 'if pr.get("halt") or her["easy"]:' 'if pr.get("halt"):'
m face 'math.atan2(dx, dz)' 'math.atan2(-dx, -dz)'
m why 'why = "the alarm" if al >= ALARM_ON else "her own fear"' 'why = "a bled main" if dev["st"].get("bleed") else "her own fear"'
m read 'if not isinstance(h, dict):' 'if h is None:'
m how 'and how == "transfer"' ''
git status --short

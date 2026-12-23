S=/tmp/claude-0/s/584272172897/scratchpad/d4-orrery/r3; W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-orrery; O=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery/probes/own.py
f=sentient/hollow/dev_orrery.py
cp $W/tests/kinds/orrery.py $S/tests/kinds/orrery.py
go(){ echo "=== $1"; PYTHONDONTWRITEBYTECODE=1 python3 -B $O $S 2>&1 | grep "^BAD\|^ok [0-9]\|Error" | cut -c1-200; cp $W/$f $S/$f; }
m(){ python3 -B - "$S/$f" "$2" "$3" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,(a,s.count(a)); open(p,'w').write(s.replace(a,b))
P
go "$1"; }
go "the committed file before this repair"
go "repaired"
m "on_free keeps the note" 'tk.pop("drawn", None)' 'pass'
m "the note not tied to its machine" 'if isinstance(note, (list, tuple)) and len(note) == 2 and note[0] == dev.get("id") else 0.0' 'if isinstance(note, (list, tuple)) else f_(note)'
m "bg recalls nothing" '        self.recall(dev, s, sm)
' ''
m "the world's tick leaves no note" '        self.remember(dev, s, sm, ah)
        ah["hr130_s"]' '        ah["drawn"] = f_(s["ml"]) / UNIT_ML
        ah["hr130_s"]'
m "catch_up recalls nothing" '        self.recall(dev, s, sm, ah)
        self.remember' '        ah["drawn"] = 0.0
        self.remember'

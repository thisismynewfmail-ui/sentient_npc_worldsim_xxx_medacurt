import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
i=s.index("**What a rule can see** ("); j=s.index("\n",i)
print(s[i:j])
s=s[:i]+'''**What a rule can see** (`v_exit_ctx.py`, `v_exit_dial.py`): `med.*`, `notes.*`, `held_h`, `hive.*` always. The rest has holes, so decide by `med.*`, or count with `CANTOR.note`:
- Of the device only `id kind deck hall slots free on jam fault broken`. An `exit` or `entry` by `dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.wear` never fires (with `is False` or `!=`: at once), and `dev.p.<dial>` gives the hive's setting, never the player's. (Dead for this on the drafts of 12:00 UTC: murmur's `dev.proc.restless`, mimic's `dev.st.rec`.)
- `ah.*` reads **0.0** out of the world (`<=` rules fire at once, `>=` never): what leaves by an `ah.*` in the world needs `lower_end` or `CANTOR.ask_v2` in your `bg`. `["world", "==", 1]` asks where she is.
- `body.*` and `mind.*` out of the world: in an `entry` as a body at rest ("rested, warm" holds, "foul, afraid" does not), in `exit` and `stops` False.
- **A key that is not there**: `==`, `<`, `>` are False, but `is False`, `!=` and `not in` are True (`v_when.py`). The row check refuses that for `dev.proc.*`, not for a `dev.st.*` key your `st0` leaves out. `dev.st.on` missing reads True.'''+s[j:]
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L)-1,"lines, longest",max(map(len,L)))

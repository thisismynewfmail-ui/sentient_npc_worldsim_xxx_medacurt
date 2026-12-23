import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("Read on `factory-next` edca05b (11:15 UTC;","Read on `factory-next` dd46038 (11:46 UTC;")
i=s.index("**What the run proves** ("); print(s[i:i+60])
sub("**What the run proves** (edca05b):","**What the run proves** (dd46038):")
sub("U-E U-C: 78 ok, 0 failed","U-E U-C: 79 ok, 0 failed")
# hooks
sub("| `session_done(H, hive, dev, slot, nid, n, sm, now)` | - | once a session; `n` None out of the world |",
    "| `session_done(H, hive, dev, slot, nid, n, sm, now)` | - | once a session, after her last `tick` or `bg` there; `n` None out of the world |\n"
    "| `slot_ok(hive, dev, slot, sm)` | bool | optional, for places that are not alike (a healer's stool): may she have it; `sm` None = may the Cantor count on filling it |")
# session without hours
sub("| `cap_vol` | read by nobody but the validator: convert it in `session_s` |",
    "| `cap_vol` | nobody converts it for you: write `session_s`. A live kind with `cap_vol`, no `cap_h` and no `session_s` is refused when it registers |")
# what a rule can see
sub("so such an exit never fires (with `is False` or `!=`: at once). `ah.*` reads",
    "so such an exit never fires (with `is False` or `!=`: at once); `dev.p.<dial>` reads the hive's setting there, never the player's (`v_kitd2.py`). `ah.*` reads")
sub("in `exit` and `stops` False. So:","in `exit` and `stops` False; `[\"world\", \"==\", 1]` asks where she is. So:")
sub("**A key that is not there**: `==`, `<`, `>` are False, but `is False`, `!=` and `not in` are True (`v_when.py`).",
    "**A key that is not there**: `==`, `<`, `>` are False, but `is False`, `!=` and `not in` are True (`v_when.py`): the row check refuses that for `dev.proc.*`, not for a `dev.st.*` key your `st0` leaves out. `dev.st.on` missing reads True.")
# the end of a session
sub("It is only ever lowered (`devices.lower_end` 676).","It is only ever lowered, to the tenth of a second below (`devices.lower_end` 676).")
# chores
sub("`dev.p.<dial>` once the player has moved it: `v_when_dial.py`)","`dev.p.<dial>`: as the player left it, else the hive's setting)")
a=s.index("**Nothing may be open at birth**: no new row has `on`"); b=s.index("\n",a)
s=s[:a]+'''**Nothing may be open at birth**: `is False`, `!=` and `not in` of a key you have not written yet are true (2.10); set a clause beside them that fails on a new machine (`["dev.occ", ">", 0]`). For a stopped machine `["dev.st.on", "is", False]` and `["dev.proc.stopped", "is", True]` are both right.'''+s[b:]
# traps
a=s.index("`math.floor(t * 10) / 10` until `kits`"); b=s.index("\n",a)
s=s[:a]+"It rounds down and never raises an end."+s[b:]
# moving
sub("## 6. What is still moving (11:35 UTC)","## 6. What is still moving (12:00 UTC)")
i=s.index("| `kitd` | in: no door takes a pregnant woman;"); j=s.index("\n",i)
s=s[:i]+"| `kitd` 607cd08 | in the preview since 11:45: all that 2.6, 2.10 and 2.12 say of `slot_ok`, `dev.p.*`, `world`, keys that are not there, `lower_end`, `session_done`; a held body steps 10 clock s at most; a crown comes off at every way out; a kind whose module fails to load stands as a dead husk |"+s[j:]
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))

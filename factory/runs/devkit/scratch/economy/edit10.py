import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("Read on `factory-next` 4bf2378 (a2bab73, 10:42 UTC, changed no file cited here). Every number","Read on `factory-next` 1418ad4 (10:54 UTC; to carry the line numbers to a later tip: `python3 DK/scratch/economy/renumber.py <old> <new>`). Every number")
sub("What the preview lacks (`chores.py`, the per-kind runner) it loads out of `fp/wp23` and `fp/wp31r` in memory.","What the preview lacks (`chores.py`) it loads out of `fp/wp23` in memory.")
sub("**What the run proves** (4bf2378):","**What the run proves** (1418ad4):")
sub("| `ECO.running(dev)` | not broken, stopped or jammed (`dev.on`, `st.on`, `dev.jam`, `st.jam`) |","| `ECO.running(dev)`, `ECO.usable(dev)` | it works now: not broken, stopped or jammed (`dev.on`, `st.on`, `dev.jam`; `st.jam` only when it is `True`, a number there is your own mask of places); the hive may seat someone here: the same, but `st.on` False is no bar in a kind whose own `st0` rests with it off (`v_rest_on.py`) |")
sub("(with `is False` or `!=`: at once). `ah.*` reads **0.0** out of the world (`<=` rules fire at once, `>=` never); `body.*` and `mind.*` clauses are False there; in an `entry` they read as a body at rest on `fp/kits`.","(with `is False` or `!=`: at once). `ah.*` reads **0.0** out of the world (`<=` rules fire at once, `>=` never). `body.*` and `mind.*` out of the world: in an `entry` as a body at rest (\"rested, warm\" holds, \"foul, afraid\" does not), in `exit` and `stops` False.")
sub("It is the hive's switch: `running()` is False while it is there and falsy, so an empty machine never starts. Leave it out","It is the hive's switch: while it is there and falsy `running()` is False and she makes nothing until your own code writes it. Leave it out")
sub("- `when` sees the whole device (`dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.jam`, `dev.fault`...);","- `when` sees the whole device (`dev.st.*`, `dev.proc.*`, `dev.tray`, `dev.jam`, `dev.fault`..., `dev.p.<dial>` once the player has moved it: `v_when_dial.py`);")
sub("U-E,U-C,OWN` (`fp/wp31r`) | U1","U-E,U-C,OWN` (on the preview since 10:54) | U1")
sub("## 6. What is still moving (10:45 UTC)","## 6. What is still moving (11:00 UTC)")
sub("Look at `$F/runs/kits/READY.md` and `kitc/READY.md` (they will say what has landed; neither exists yet), merge `factory-next`, run section 3 again before your last gate.","Look at `READY.md` in `$F/runs/kits`, `kitd`, `kitp`, `kitm`, `kitc` (what has landed, item by item), merge `factory-next`, run section 3 again before your last gate.")
i=s.index("| `fp/kits` 2f68811 | in: "); j=s.index("\n",i)
s=s[:i]+"| `fp/kits` | in the preview since 10:47: `ECO.usable`, `st.jam` as a mask, `body.*` and `mind.*` in entry rules out of the world. To come: hook errors reported; `eco_signal`; knowledge decay and its readers; `may_arc` for a planned launch; hoard in `needs`; `ECO.put` of a line refused; `eco_units` asked only while it runs; `stale:hands:<skill>`, `stale:lexicon:<town>`; `growth.wear(...)` |\n| `kitd` | `lower_end` floored; a place with a role of its own (`slot_ok`); rules on keys your row does not declare refused; a crown taken off at every way out |"+s[j:]
i=s.index("| `fp/wp31r` cc91ddd |"); j=s.index("\n",i)
s=s[:i]+"| `fp/wp31r` 9c9975f | in the preview: the whole runner, `--self-test`; `--world` to come |"+s[j:]
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))

import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
a=s.index('- **"0.0 + needs"** = write 0.0'); b=s.index("| kind (places) | the engine takes, makes a game hour | yours |")
s=s[:a]+'''- **"0.0 + needs"** = write 0.0 in the row and pay at the event, by a chore's `needs` or by `ECO.draw`. The same for a *product* that comes at times (a pressed dose, a finished design): 0.0 in `makes`, and `LG.put` your own constant x `ECO.rate(hive, dev)` when it is done (`ECO.made` gives 0 then). Only the settle and `ECO.made` read the numbers; Cantor, growth, E10 and the validator read the keys (`v_zero_rows.py`).
- **A number that is not 0.0 must be ONE PLACE's share of a steady flow**: `U-E` asks row x places. A beam is `4.0` with `eco_units` 0 unless both work, else None; `8.0` with `eco_units` 1 makes the same water, but the runner misses it by 2 % (`v_places.py`; reported). A *line* cannot be 0.0, the settle multiplies it: one that comes at times (the Censer's calm) is red in U-E whatever you write. Reported.
- **U-E's women have fear .25 and no grades.** If your yield hangs on either, say so in `tests/kinds/<key>.py`: `def woman(bed, her, t): her.pin(fear=0.0); her.med["grade"] = {g: 1.0 for g in KS.GRADES}` and `REACH = {"woman": woman}`. That alone turns ignition's charge and galvanic's power green (`CALM=1 v_ue_kinds.py <key>`). Red on the drafts at 11:33 UTC: mindseye (designs, tools), bloom, orrery (haem: one draw a day, not .58 an hour), yoke (water, weighed by bond and tone), galvanic (salt, water), inmost (lumen), censer, ganglion (nerve).

'''+s[b:]
sub("Read on `factory-next` 46b0af4 (10:58 UTC;","Read on `factory-next` edca05b (11:15 UTC;")
sub("**What the run proves** (46b0af4):","**What the run proves** (edca05b):")
sub("## 6. What is still moving (11:00 UTC)","## 6. What is still moving (11:35 UTC)")
sub("| `fp/wp31r` 9c9975f | in the preview: the whole runner, `--self-test`; `--world` to come |","| `fp/wp31r` 7adb5dd | in the preview: the whole runner, `--self-test`, `REACH[\"woman\"]` and `[\"bed\"]`; `--world` to come |")
i=s.index("| `kitd` | `lower_end` floored;"); j=s.index("\n",i)
s=s[:i]+"| `kitd` | in: no door takes a pregnant woman; short absences and blood given back count. To come: `lower_end` floored; a place with a role of its own (`slot_ok`); rules on keys your row does not declare refused; a crown taken off at every way out |"+s[j:]
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))

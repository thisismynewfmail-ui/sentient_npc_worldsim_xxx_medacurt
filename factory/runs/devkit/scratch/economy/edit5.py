import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
a=s.index("Measured with every place full, everything it eats in plenty"); b=s.index("| kind (places) | the engine takes, makes a game hour | yours |")
s=s[:a]+'''Measured with every place full, everything it eats in plenty, `mx` 1.1 (`v_rows33r.py`). **Bold: the row's number is not what its page means**; the right-hand side says how to put it right.

- **"0.0 + needs"** = write 0.0 in the row and pay at the event, by a chore's `needs` or by `ECO.draw`. The same for a *product* that comes at times (a pressed dose, a finished design): 0.0 in `makes`, and `LG.put` your own constant x `ECO.rate(hive, dev)` when it is done (`ECO.made` gives 0 then). The Cantor and the growth read only the keys of `makes`.
- **A number that is not 0.0 must be ONE PLACE's share of a steady flow**: `U-E` asks row x places (`v_places.py`: a beam as `8.0` with `eco_units` 1 fails by 51 %; `4.0` with `eco_units` 0 unless both work, else None, makes the same water and passes). On the drafts of 10:20 UTC U-E is red for this in yoke, galvanic, censer, thorn (`v_ue_kinds.py <key>`).
- A *line* cannot be 0.0, the settle multiplies it: one that comes at times (the Censer's calm, breath by breath) is red in U-E whatever you write. Reported.

'''+s[b:]
sub("no calm while it does not breathe (`eco_units`) |","calm only while its breath lies there (`eco_units`) |")
sub("heat only in the fever (`eco_units` 0 otherwise); serum 3 doses x titre |","heat only in the fever (`eco_units` 0 otherwise); serum at the press, 3 doses x titre: 0.0, put it yourself |")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))

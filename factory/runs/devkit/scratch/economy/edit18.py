import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
i=s.index("- **A number that is not 0.0 must be ONE PLACE's share"); j=s.index("| kind (places) | the engine takes, makes a game hour | yours |")
s=s[:i]+'''- **A number that is not 0.0 must be a steady flow, best ONE PLACE's share**: `U-E` asks row x places. A beam is `4.0` with `eco_units` 0 unless both work, else None. A whole machine's rate (`8.0`, `eco_units` exactly 1 while it runs) flows as well, but today's runner reads it 2 to 9 % short (`v_places.py`, `v_whole_rate.py`) and asks an *eat* of it x places all the same; both reported: do not bend a sound row for these two. A *line* cannot be 0.0, the settle multiplies it: one that comes at times (the Censer's calm) is red in U-E whatever you write. Reported.
- **U-E's women have fear .25 and no grades.** If your yield hangs on either, say so in `tests/kinds/<key>.py`: `def woman(bed, her, t): her.pin(fear=0.0); her.med["grade"] = {g: 1.0 for g in KS.GRADES}` and `REACH = {"woman": woman}` (`REACH["bed"]`: what stands round it). That alone turned ignition's charge and galvanic's power green (`CALM=1 v_ue_kinds.py <key>`).
- Red in U-E on the drafts of 12:00 UTC: mindseye (designs, tools), bloom (bloom) and orrery (haem, .58 an hour only while she is drawn, 2.9 once a day): 0.0 and the event; inmost (lumen); galvanic (power: her fear; heat, salt, water: the runner's); yoke: the runner's; ganglion (nerve: trap 18); censer.

'''+s[j:]
sub("over 1 to 30 gh: each number of `makes` and `eats` x **places** at 2 % (a 0.0 is \"by the event\": your own file counts it)",
    "its chores done meanwhile, over 1 to 30 gh: each number of `makes` and `eats` x **places** at 2 % (2.5; a 0.0 is \"by the event\": your own file counts it)")
sub("0 failures on the preview since 10:42 UTC (12 at 4bf2378: merge first)","0 failures on the preview (12 at 4bf2378: merge first)")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L)-1,"lines, longest",max(map(len,L)))

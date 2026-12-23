import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("On every branch only `blackstart` (the `spark` chore) and `walk` (Drones carry crates) have anyone who acts; hidden trays empty by themselves after 2 gh (loom 3), watched ones by the `collect` chore. `water`, `wheel` and `crank` are only shown.",
"The framework acts on `blackstart` (the `spark` chore), `walk` (Drones carry crates) and `trays` (`collect`; hidden ones empty by themselves after 2 gh, loom 3). **`water`, `wheel` and `crank` are only flags: the machine that goes without brings the chore**, asking the line itself: `[\"hive.line.water\", \"<\", 0.25]` by a Drone (drafts of vigil, shelfward), `[\"hive.line.torque\", \"<\", 0.3]` by a Keeper at a third of the pace (carousel), sap under .25 by a Wright (shelfward). Needs one of these lines and can be worked by hand? Write it.")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))

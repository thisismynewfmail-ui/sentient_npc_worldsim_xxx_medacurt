import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("- [ ] `stops`, SHED, DIM, stop and jam: nothing is done to her; she sits, she is never held tighter","- [ ] `stops`, SHED, stop and jam: nothing is done to her, she sits, she is never held tighter; DIM: all of it slower by the same factor")
sub("- [ ] `entry`, `exit`, `stops` read `med.*`, `notes.*`, `held_h`, `hive.*` only; the exit's kinds are gentler than mine","- [ ] `entry`, `exit` read `med.*`, `notes.*`, `held_h`, `hive.*` (a `body.*` clause counts in the world only); the exit's kinds are gentler than mine")
sub("| `fp/wp23` 94400aa |","| `fp/wp23` 143a88d |")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)

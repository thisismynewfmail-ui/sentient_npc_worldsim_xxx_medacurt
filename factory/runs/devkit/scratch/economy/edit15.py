import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("orrery (haem: one draw a day, not .58 an hour)","orrery (haem: .58 an hour only while she is drawn, 2.9 once a day)")
sub("`fp/wp28` moves hush","`wip/wp28-b2` moves hush")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))

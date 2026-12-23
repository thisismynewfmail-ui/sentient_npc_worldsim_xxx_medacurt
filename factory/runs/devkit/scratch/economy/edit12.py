import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("and a machine short of torque makes nothing and **goes on eating salt and water** (economy.py:2682).","and a machine short of torque makes nothing and **goes on eating salt and water** (economy.py:2682; `v_idle_eats.py`: .2 salt and .4 water a gh while it stands).")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))

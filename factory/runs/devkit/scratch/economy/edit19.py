import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
for head in ("| `fp/wp29` d265480 |","| `fp/wp21b` bd3de52 |"):
    i=s.index(head); j=s.find("\n",i); s=s[:i]+(s[j+1:] if j>=0 else "")
sub("and `forget_standins()`.\nThere is no `--kind`","and `forget_standins()`. There is no `--kind`")
s=s.rstrip("\n")+"\n"
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L)-1,"lines, longest",max(map(len,L)))

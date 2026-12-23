import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
sub("Read on `factory-next` 1418ad4 (10:54 UTC;","Read on `factory-next` 46b0af4 (10:58 UTC;")
sub("**What the run proves** (1418ad4):","**What the run proves** (46b0af4):")
sub("| `line_zero:<line>@dev:<h>`, `@deck` | only this device's share (one deck's) is missing; h 0 = until mended | the same |","| `line_zero:<line>@dev:<h>`, `@deck` | only this device's share (one deck's: the one the player picked with the verb's `ArgSpec.pick`, else its own) is missing; h 0 = until mended | the same |")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))
